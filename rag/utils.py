"""
Utility to discover a working Gemini embedding model name.
Tries a short list of candidates and returns the first one that
the GoogleGenerativeAIEmbeddings constructor accepts.
"""

from __future__ import annotations

import os
from typing import List

from langchain_google_genai import GoogleGenerativeAIEmbeddings
from google.api_core import exceptions as core_exceptions  # for catching 404/etc.

# Ordered list of model names that have been known to work.
# The list is short so the fallback is fast.
_CANDIDATE_MODELS: List[str] = [
  "models/gemini-embedding-2",      # <-- This is what the curl test confirms works
  "models/text-embedding-004",      # <-- Google's newer embedding model
  "text-embedding-004",             # <-- without prefix for some API versions
  "models/embedding-001",           # <-- Standard embedding model
  "embedding-001",                  # <-- without prefix
]

def get_embedding_model_name() -> str:
  """
  Try each candidate model name until one loads without error.
  Returns the model string that succeeded.
  Raises RuntimeError if none of the candidates work.
  """
  api_key = os.getenv("GOOGLE_API_KEY")
  if not api_key:
      raise RuntimeError("GOOGLE_API_KEY environment variable is not set.")

  for model_name in _CANDIDATE_MODELS:
      try:
          # Attempt to create the embeddings object – this will hit the API
          # and raise if the model is not found / not supported.
          _ = GoogleGenerativeAIEmbeddings(
              model=model_name,
              google_api_key=api_key
          )
          # If we get here, the model works.
          return model_name
      except (core_exceptions.NotFound, core_exceptions.InvalidArgument,
              ValueError) as exc:  # pragma: no cover – only happens on bad model
          # Silently try the next candidate
          continue
      except Exception as exc:  # pragma: no cover – unexpected error
          # If it's something else (network, auth, etc.) we bubble up
          raise RuntimeError(
              f"Unexpected error while testing embedding model '{model_name}': {exc}"
          ) from exc

  # If we exhausted the list:
  raise RuntimeError(
      "None of the candidate embedding models worked. "
      f"Tried: {_CANDIDATE_MODELS}. "
      "Check your GOOGLE_API_KEY, network connectivity, and that the Gemini API is enabled for your project."
      )