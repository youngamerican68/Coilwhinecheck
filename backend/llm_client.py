"""
LLM client for audio analysis interpretation.

This module provides an abstraction layer for calling LLMs (OpenAI or Anthropic)
to interpret audio features and generate human-readable diagnoses.

For MVP: This is a stub that returns mock data. Uncomment the real API calls
when you're ready to wire in your API keys.
"""
import json
import os
from typing import Optional

from schemas import AudioFeatures, LLMAnalysisResult, RiskLevel


async def analyze_with_llm(
    features: AudioFeatures,
    user_notes: Optional[str] = None
) -> LLMAnalysisResult:
    """
    Analyze audio features using an LLM to generate a diagnosis.

    This function takes the extracted DSP features and sends them to an LLM
    (OpenAI GPT-4 or Anthropic Claude) to get a human-readable interpretation.

    Args:
        features: Extracted audio features from DSP analysis
        user_notes: Optional context provided by the user (e.g., "RTX 4090 under full load")

    Returns:
        LLMAnalysisResult: Structured diagnosis with summary, risk level, etc.

    Note:
        In MVP mode, this returns mock data. See commented examples below for
        real API integration.
    """
    # Build the prompt
    prompt = _build_analysis_prompt(features, user_notes)

    # --- MOCK RESPONSE FOR MVP (remove when ready to use real API) ---
    # This generates a reasonable fake response based on the features
    return _generate_mock_response(features)

    # --- REAL OPENAI IMPLEMENTATION (uncomment when ready) ---
    # return await _analyze_with_openai(prompt, features)

    # --- REAL ANTHROPIC IMPLEMENTATION (uncomment when ready) ---
    # return await _analyze_with_anthropic(prompt, features)


def _build_analysis_prompt(features: AudioFeatures, user_notes: Optional[str]) -> str:
    """
    Construct the LLM prompt from features and context.

    Args:
        features: Extracted audio features
        user_notes: User-provided context

    Returns:
        str: Formatted prompt for LLM
    """
    features_json = features.model_dump_json(indent=2)

    user_context = f"\n\nUser's situation:\n{user_notes}" if user_notes else ""

    prompt = f"""You are an expert in GPU hardware acoustics and diagnostics. A user has recorded audio from their computer while their GPU is under load. They want to understand if the noise is normal or indicates a problem.

Below are the extracted audio features from digital signal processing:

{features_json}

{user_context}

Please provide a structured analysis with the following components:

1. **diagnosis_summary**: A brief, plain-language explanation (2-3 sentences) of what this sound likely is. Avoid jargon.

2. **detailed_explanation**: A more technical paragraph explaining the acoustic signature, what might be causing it, and any relevant context about GPU operation.

3. **risk_level**: Choose one:
   - "likely_harmless": Normal operation, no action needed
   - "monitor": Worth keeping an eye on, but not urgent
   - "seek_support": Concerning enough to contact manufacturer or check warranty

4. **confidence**: A decimal from 0.0 to 1.0 indicating your confidence in this assessment.

5. **warranty_report_text**: A formal, objective paragraph that the user could copy-paste into a support ticket or RMA request. Include technical details and timestamps.

Respond in JSON format with these exact keys.
"""
    return prompt


def _generate_mock_response(features: AudioFeatures) -> LLMAnalysisResult:
    """
    Generate a mock LLM response based on features.

    This simulates what a real LLM would return by using simple heuristics
    on the extracted features.

    Args:
        features: Extracted audio features

    Returns:
        LLMAnalysisResult: Mock analysis result
    """
    # Heuristic decision tree for mock response
    sp = features.spectral_profile
    tp = features.temporal_profile

    # High narrowband likelihood + high frequency = coil whine
    if sp.narrowband_tone_likelihood > 0.6 and sp.high_band_energy > 0.5:
        return LLMAnalysisResult(
            diagnosis_summary=(
                "This audio exhibits characteristics typical of coil whine, a high-pitched electronic tone "
                "caused by vibrations in the GPU's power delivery components. While annoying, coil whine is "
                "generally not harmful to your hardware."
            ),
            detailed_explanation=(
                f"The recording shows a prominent narrowband tone at approximately {sp.dominant_frequency_hz:.0f} Hz, "
                f"with {sp.high_band_energy * 100:.0f}% of the energy concentrated in the high-frequency range (2-20 kHz). "
                "This acoustic signature is consistent with electromagnetic coil vibration, which occurs when inductors "
                "and capacitors resonate under high electrical load. The relatively stable loudness variance "
                f"({tp.loudness_variance:.3f}) suggests a steady electrical load rather than mechanical failure."
            ),
            risk_level="likely_harmless",
            confidence=0.82,
            warranty_report_text=(
                f"Technical analysis of audio recording ({features.duration_seconds:.1f} seconds, "
                f"average {features.avg_loudness_db:.1f} dBFS) indicates a narrowband acoustic emission centered at "
                f"{sp.dominant_frequency_hz:.0f} Hz with {sp.narrowband_tone_likelihood * 100:.0f}% tonal characteristics. "
                "This signature is consistent with coil whine from power delivery components under load. "
                "While this is typically considered normal operation, persistent coil whine may be grounds for "
                "warranty service depending on manufacturer policy."
            )
        )

    # Many spikes + low frequency dominance = potential fan/bearing issue
    elif tp.num_spikes > 15 and sp.low_band_energy > 0.4:
        return LLMAnalysisResult(
            diagnosis_summary=(
                "The audio contains frequent clicking or grinding sounds concentrated in the low-frequency range, "
                "which may indicate a fan bearing issue or debris interfering with fan blades. This warrants closer inspection."
            ),
            detailed_explanation=(
                f"Analysis detected {tp.num_spikes} distinct acoustic events (clicks/pops) over {features.duration_seconds:.1f} seconds, "
                f"with {sp.low_band_energy * 100:.0f}% of energy below 500 Hz. This pattern is more consistent with mechanical "
                "interference than normal electrical operation. Possible causes include worn fan bearings, cable contact with "
                "fan blades, or debris in the cooling system. The high loudness variance "
                f"({tp.loudness_variance:.3f}) further suggests irregular mechanical motion."
            ),
            risk_level="monitor",
            confidence=0.71,
            warranty_report_text=(
                f"Audio analysis of GPU under load ({features.duration_seconds:.1f} seconds) reveals {tp.num_spikes} transient "
                f"acoustic events and dominant low-frequency content ({sp.low_band_energy * 100:.0f}% below 500 Hz). "
                "This signature is atypical for normal GPU operation and suggests potential mechanical issues with the cooling system. "
                "Recommend visual inspection of fans and consideration of warranty service if issue persists or worsens."
            )
        )

    # High variance + many spikes = potentially concerning
    elif tp.loudness_variance > 0.5 and tp.num_spikes > 20:
        return LLMAnalysisResult(
            diagnosis_summary=(
                "The recording shows highly variable and intermittent noise patterns that don't fit typical GPU sounds. "
                "This could indicate electrical instability or a loose component. We recommend investigating further."
            ),
            detailed_explanation=(
                f"The audio exhibits unusually high loudness variance ({tp.loudness_variance:.3f}) combined with "
                f"{tp.num_spikes} distinct acoustic events, suggesting inconsistent behavior. While some variation is normal "
                "during dynamic workloads, this level of instability may indicate poor electrical contact, a failing component, "
                "or software-related issues (e.g., power limit throttling causing rapid load changes)."
            ),
            risk_level="seek_support",
            confidence=0.65,
            warranty_report_text=(
                f"Acoustic analysis of {features.duration_seconds:.1f}-second recording under GPU load reveals atypical patterns: "
                f"loudness variance of {tp.loudness_variance:.3f} (high) and {tp.num_spikes} transient events. "
                f"Average loudness measured at {features.avg_loudness_db:.1f} dBFS. This signature does not match expected "
                "profiles for normal coil whine or standard fan operation. Recommend diagnostic evaluation and consideration "
                "of hardware warranty options."
            )
        )

    # Default: seems relatively normal
    else:
        return LLMAnalysisResult(
            diagnosis_summary=(
                "The audio appears to show typical GPU operation noise, likely a combination of fan airflow and minor "
                "electronic sounds. No obvious red flags detected, but continue to monitor if you notice changes."
            ),
            detailed_explanation=(
                f"The recording ({features.duration_seconds:.1f} seconds) shows a balanced spectral distribution with "
                f"{sp.low_band_energy * 100:.0f}% low-frequency, {sp.mid_band_energy * 100:.0f}% mid-frequency, and "
                f"{sp.high_band_energy * 100:.0f}% high-frequency content. The moderate number of acoustic events "
                f"({tp.num_spikes}) and stable loudness variance ({tp.loudness_variance:.3f}) are within normal ranges "
                "for GPU operation under load. This suggests healthy cooling system operation without significant mechanical issues."
            ),
            risk_level="likely_harmless",
            confidence=0.75,
            warranty_report_text=(
                f"Audio analysis conducted on {features.duration_seconds:.1f}-second sample during GPU load. "
                f"Measurements: average loudness {features.avg_loudness_db:.1f} dBFS, {tp.num_spikes} transient events, "
                f"loudness variance {tp.loudness_variance:.3f}. Spectral analysis shows balanced frequency distribution. "
                "Acoustic signature is consistent with normal GPU operation. No immediate hardware concerns identified."
            )
        )


# --- COMMENTED EXAMPLES FOR REAL API INTEGRATION ---

async def _analyze_with_openai(prompt: str, features: AudioFeatures) -> LLMAnalysisResult:
    """
    Call OpenAI GPT-4 for analysis.

    Uncomment and configure when ready to use.

    Example usage:
        export OPENAI_API_KEY="sk-..."

    ```python
    from openai import AsyncOpenAI

    client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    response = await client.chat.completions.create(
        model="gpt-4-turbo-preview",
        messages=[
            {"role": "system", "content": "You are an expert GPU hardware diagnostician."},
            {"role": "user", "content": prompt}
        ],
        response_format={"type": "json_object"},
        temperature=0.3
    )

    result_json = json.loads(response.choices[0].message.content)
    return LLMAnalysisResult(**result_json)
    ```
    """
    raise NotImplementedError("OpenAI integration not yet configured")


async def _analyze_with_anthropic(prompt: str, features: AudioFeatures) -> LLMAnalysisResult:
    """
    Call Anthropic Claude for analysis.

    Uncomment and configure when ready to use.

    Example usage:
        export ANTHROPIC_API_KEY="sk-ant-..."

    ```python
    from anthropic import AsyncAnthropic

    client = AsyncAnthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    response = await client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=1500,
        temperature=0.3,
        system="You are an expert GPU hardware diagnostician. Always respond with valid JSON.",
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    # Extract JSON from response
    result_json = json.loads(response.content[0].text)
    return LLMAnalysisResult(**result_json)
    ```
    """
    raise NotImplementedError("Anthropic integration not yet configured")
