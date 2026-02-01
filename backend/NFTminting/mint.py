"""
DEPRECATED: This file is kept for backward compatibility.
Please use ethereum_mint.py for Ethereum minting instead.

This file now redirects to the Ethereum implementation.
"""
import os
import sys

# Import the new Ethereum minting implementation
sys.path.insert(0, os.path.dirname(__file__))
from ethereum_mint import mint_latest, mint_image

# Re-export for backward compatibility
__all__ = ['mint_latest', 'mint_image']

# Show deprecation warning
import warnings
warnings.warn(
    "mint.py is deprecated. Use ethereum_mint.py instead. "
    "This file now uses Ethereum blockchain instead of Flow.",
    DeprecationWarning,
    stacklevel=2
)
