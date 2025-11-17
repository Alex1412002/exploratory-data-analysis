from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional

from ..storage.minio_client import MinioClient
from ..preprocessing.loader import DataLoader
from ..preprocessing.transformer import DataTransformer
from ..mining.transactional.apriori import AprioriMiner
from ..mining.sequential.prefixspan import PrefixSpanMiner

router = APIRouter(prefix="/mining", tags=["mining"])


# Request/Response Models
class MiningRequest(BaseModel):
    """
    Base mining request
    """
    bucket_name: str = Field(..., description="MinIO bucket name")
    file_path: str = Field(..., description="Path to cleaned JSON file")
    data_type: str = Field(..., description="'transactional' or 'sequential'")
    min_support: float = Field(0.01, description="Minimum support threshold")


class AprioriRequest(MiningRequest):
    """
    Apriori algorithm request
    """
    max_length: Optional[int] = Field(None, description="Maximum pattern length")


class PatternResponse(BaseModel):
    """Pattern mining response"""
    success: bool
    message: str
    algorithm: str
    patterns: List[dict]
    statistics: dict


# Endpoints
@router.post("/apriori", response_model=PatternResponse)
async def apriori_mining(request: AprioriRequest):
    """
    Run Apriori algorithm on cleaned transactional data.
    
    Use the cleaned JSON file (NOT aggregated) from preprocessing.
    """
    try:
        if request.data_type != "transactional":
            raise HTTPException(
                status_code=400,
                detail="Apriori requires transactional data type"
            )
        
        # Initialize MinIO client
        minio_client = MinioClient()
        
        # 1. Charger le DataFrame avec DataLoader
        dataframe = DataLoader.from_minio(
            minio_client=minio_client,
            bucket_name=request.bucket_name,
            file_path=request.file_path,  # Should be cleaned/*.json
            format_type="auto"
        )
        
        # 2. Convertir en format mining avec DataTransformer
        transformer = DataTransformer()
        transactions = transformer.to_transactions(dataframe)
        
        # 3. Run Apriori
        miner = AprioriMiner(
            min_support=request.min_support,
            max_length=request.max_length
        )
        patterns = miner.fit(transactions)
        
        # Format results
        patterns_data = []
        for pattern in patterns:
            patterns_data.append({
                "items": sorted(list(pattern.items)),
                "support": pattern.support,
                "support_ratio": pattern.support / len(transactions)
            })
        
        # Get statistics
        stats = miner.get_statistics()
        
        return PatternResponse(
            success=True,
            message=f"Found {len(patterns)} frequent patterns",
            algorithm="Apriori",
            patterns=patterns_data,
            statistics=stats
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error during Apriori mining: {str(e)}"
        )


@router.post("/prefixspan", response_model=PatternResponse)
async def prefixspan_mining(request: MiningRequest):
    """
    Run PrefixSpan algorithm on cleaned sequential data.
    
    Use the cleaned JSON file from preprocessing.
    """
    try:
        if request.data_type != "sequential":
            raise HTTPException(
                status_code=400,
                detail="PrefixSpan requires sequential data type"
            )
        
        minio_client = MinioClient()
        
        # 1. Charger le DataFrame avec DataLoader
        dataframe = DataLoader.from_minio(
            minio_client=minio_client,
            bucket_name=request.bucket_name,
            file_path=request.file_path,
            format_type="auto"
        )
        
        # 2. Convertir en format mining avec DataTransformer
        transformer = DataTransformer()
        sequences = transformer.to_sequences(dataframe)
        
        # 3. Run PrefixSpan
        miner = PrefixSpanMiner(min_support=request.min_support)
        patterns = miner.fit(sequences)
        
        # Format results
        patterns_data = []
        for pattern in patterns:
            patterns_data.append({
                "sequence": list(pattern.items),  # Preserves order
                "support": pattern.support,
                "support_ratio": pattern.support / len(sequences)
            })
        
        stats = {
            "total_patterns": len(patterns),
            "n_sequences": len(sequences),
            "min_support": request.min_support
        }
        
        return PatternResponse(
            success=True,
            message=f"Found {len(patterns)} frequent sequences",
            algorithm="PrefixSpan",
            patterns=patterns_data,
            statistics=stats
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error during PrefixSpan mining: {str(e)}"
        )


# Example usage from frontend:
"""
// 1. Upload and preprocess data
const cleanResponse = await fetch('/preprocessing/clean', {
    method: 'POST',
    body: JSON.stringify({
        bucket_name: 'eda',
        file_path: 'datasets/retail.csv',
        data_type: 'transactional',
        min_length: 2,
        normalize_names: true
    })
});

const { cleaned_file_path } = await cleanResponse.json();

// 2. Run mining on cleaned file
const miningResponse = await fetch('/mining/apriori', {
    method: 'POST',
    body: JSON.stringify({
        bucket_name: 'eda',
        file_path: cleaned_file_path,  // Use cleaned file!
        data_type: 'transactional',
        min_support: 0.01,
        max_length: 5
    })
});

const { patterns, statistics } = await miningResponse.json();
console.log(`Found ${patterns.length} patterns`, statistics);
"""
