"""Test that overlay providers with mismatched models.dev keys resolve correctly.

HERMES_OVERLAYS keys may be models.dev IDs (e.g. "kimi-for-coding") while
_PROVIDER_MODELS and config.yaml use Hermes IDs ("kimi-coding").  The slug
resolution in list_authenticated_providers() Section 2 must bridge this gap.

Covers: #5223, #6492
"""

import os
from unittest.mock import patch


from hermes_cli.model_switch import list_authenticated_providers


# -- Overlay slug resolution (env var path) ----------------------------------

@patch.dict(os.environ, {"KIMI_API_KEY": "fake-kimi"}, clear=False)
def test_overlay_provider_uses_hermes_slug():
    """kimi-for-coding overlay should resolve to slug='kimi-coding' with curated models."""
    providers = list_authenticated_providers(current_provider="kimi-coding")

    kimi = next((p for p in providers if p["slug"] == "kimi-coding"), None)
    assert kimi is not None, "kimi-coding should appear when KIMI_API_KEY is set"
    assert kimi["total_models"] > 0, "kimi-coding should have curated models"
    assert kimi["is_current"] is True

    # Must NOT appear under the models.dev key
    kimi_md = next((p for p in providers if p["slug"] == "kimi-for-coding"), None)
    assert kimi_md is None, "kimi-for-coding slug should not appear (resolved to kimi-coding)"




# -- kimi-for-coding alias in auth.py ----------------------------------------



# -- Generic slug mismatch providers -----------------------------------------
