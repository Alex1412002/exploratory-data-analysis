import json

from fastapi import APIRouter, HTTPException

from ..core.models.api import SamplingRequest, SamplingResponse
from ..domain.sampling.feedback import FeedbackManager
from ..domain.sampling.sampler import create_sampler
from ..infrastructure.storage.minio_client import MinioClient

router = APIRouter(prefix="/sampling", tags=["sampling"])


@router.post("/refine", response_model=SamplingResponse)
async def refine_sampling(request: SamplingRequest):
    """
    Refine mining results based on user feedback.
    """
    print(request)
    try:
        # DEBUG: Log incoming request
        # print(f"[DEBUG] [SAMPLING] Request received:")
        # print(f"  - bucket_name: {request.bucket_name}")
        # print(f"  - file_path: {request.file_path}")
        # print(f"  - feedback count: {len(request.feedback)}")
        # print(f"  - k: {request.k}")
        # print(f"  - strategy: {request.strategy}")
        # for i, item in enumerate(request.feedback[:3]):  # Log first 3 feedback items
        #     print(
        #         f"  - feedback[{i}]: pattern={item.pattern}, feedback={item.feedback}"
        #     )

        # 1. Load original patterns from MinIO
        minio_client = MinioClient()
        try:
            file_buffer = minio_client.get_file(request.bucket_name, request.file_path)
            payload = file_buffer.read().decode("utf-8")
            data = json.loads(payload) if payload else {}
            print("data: ", data)
        except Exception as e:
            raise HTTPException(
                status_code=404, detail=f"Result file not found: {str(e)}"
            )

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

        # DEBUG: Log patterns info
        print(f"[DEBUG] [SAMPLING] Loaded {len(all_patterns)} patterns from file")
        if all_patterns:
            print(
                f"[DEBUG] [SAMPLING] First pattern keys: {list(all_patterns[0].keys())}"
            )
            print(f"[DEBUG] [SAMPLING] First pattern: {all_patterns[0]}")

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

        # DEBUG: Log scores info
        print(f"[DEBUG] [SAMPLING] base_scores count: {len(base_scores)}")
        none_scores = [i for i, s in base_scores.items() if s is None]
        print(
            f"[DEBUG] [SAMPLING] None scores at indices: {none_scores[:10] if none_scores else 'none'}"
        )
        if base_scores:
            first_scores = {k: base_scores[k] for k in list(base_scores.keys())[:5]}
            print(f"[DEBUG] [SAMPLING] First 5 scores: {first_scores}")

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
