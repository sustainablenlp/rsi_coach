"""Vercel entry point for the existing HTTP request handler."""

from app import RequestHandler


class handler(RequestHandler):
    """Expose the app routes as a Vercel Python Function."""
