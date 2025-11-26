import json

from fastapi import APIRouter, HTTPException

from backend.src.api.models import (
    GenericDirectPatternSamplingRequest,
    GenericDirectPatternSamplingResponse,
)
from backend.src.output_pattern_sampling import GDPS

from ...storage.minio_client import MinioClient
from ..utils import get_file, put_file_json

router = APIRouter(prefix="/output_pattern_sampling", tags=["output_pattern_sampling"])


@router.post("/gdps", response_model=GenericDirectPatternSamplingResponse)
async def generic_direct_pattern_sampling(request: GenericDirectPatternSamplingRequest):
    try:
        minio_client = MinioClient()

        dataframe = get_file(
            minio_client,
            request,
        )

        sampler = GDPS(
            df=dataframe,
            k=request.k,
            m=request.m,
            u_norm=request.u_norm,
            mu=request.mu,
            alpha=request.alpha,
        )
        patterns = sampler.sample()

        output_path = put_file_json(
            patterns, minio_client, request, "gdps", "_gdps.json"
        )

        statistics = {}

        return GenericDirectPatternSamplingResponse(
            success=True,
            message="Generic Direct Pattern Sampling successfully executed",
            sampled_file_path=output_path,
            statistics=statistics,
            sample_data=patterns.iloc[:, 1],
        )

    except HTTPException:
        raise
    except Exception as e:
        print(f"[ERROR] [GDPS]: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error during Generic Direct Pattern Sampling: {str(e)}",
        )


@router.post("/refine", response_model=SamplingResponse)
async def refine_sampling(request: SamplingRequest):
    """
    Refine mining results based on user feedback.
    """
    try:
        # 1. Load original patterns from MinIO
        minio_client = MinioClient()

        # Extract patterns list from the JSON structure
        # The structure from mining.py is a JSON serialization of a DataFrame
        # It usually looks like [{"pattern": [...], "support": ...}, ...] if oriented 'records'
        # Or it might be the result of `put_file_json` which saves the dataframe.

        all_patterns = []
        if isinstance(data, list):
            all_patterns = data
        elif isinstance(data, dict) and "dataframe" in data:
            all_patterns = data["dataframe"]

        if not all_patterns:
            return SamplingResponse(
                success=False,
                patterns=[],
                message="No patterns found in the result file.",
            )

        # 2. Initialize Feedback Manager and apply feedback
        feedback_manager = FeedbackManager()

        for item in request.feedback:
            feedback_manager.add_feedback(item.pattern, item.feedback)

        # 3. Initialize Sampler
        # We use the base PatternSampler to calculate initial scores
        sampler = create_sampler(method="importance", scoring_strategy=request.strategy)
        sampler.fit(all_patterns)

        # 4. Adjust scores based on feedback
        base_scores = sampler.get_scores()
        adjusted_scores = feedback_manager.adjust_scores(all_patterns, base_scores)

        # Update sampler scores
        sampler.scores = adjusted_scores

        # Inject scores into patterns so they are returned to the frontend
        for i, score in adjusted_scores.items():
            if i < len(all_patterns):
                all_patterns[i]["score"] = float(score)

        # 5. Sample k patterns
        # We use importance sampling to pick the best ones based on the new scores
        sampled_patterns = sampler.sample(k=request.k, method="importance")

        # Sort by score descending for better UX
        sampled_patterns.sort(key=lambda x: x.get("score", 0), reverse=True)

        return SamplingResponse(
            success=True,
            patterns=sampled_patterns,
            message=f"Successfully sampled {len(sampled_patterns)} patterns based on feedback.",
        )

    except HTTPException:
        raise
    except Exception as e:
        print(f"[ERROR] [SAMPLING]: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error during sampling: {str(e)}")
