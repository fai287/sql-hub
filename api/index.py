"""Vercel serverless entrypoint.

Vercel's @vercel/python runtime detects the ASGI `app` variable and serves it.
All routes are rewritten to this function via vercel.json.
"""
from backend.main import app  # noqa: F401
