"""
LLM-powered coaching feedback (Grok / xAI).

Design rule: the Python scoring engine stays authoritative. Everything in this
package only EXPLAINS numbers that app/ai/pipeline.py already produced, and the
validator rejects anything that is not backed by those numbers.

The modules here are DB-free and framework-free on purpose (stdlib only) so the
safety logic can be unit-tested without FastAPI/SQLAlchemy.
"""
