# បក្សីកីឡាភ្នាល់ - SB S24 Match Center Bot

A production-ready Khmer-language sports Match Center Telegram bot built with **Python 3.11+**, **aiogram 3.x**, and **FastAPI**, engineered for effortless deployment on **Render.com**.

## Project Structure
- `main.py` - Core bot application logic, Telegram handlers, callbacks, and FastAPI webhook server.
- `config.py` - Environment configuration using Pydantic Settings.
- `requirements.txt` - Python project dependencies.
- `render.yaml` - Render Web Service blueprint configuration.
- `README.md` - Project documentation.

## Deployment on Render.com
1. Create a new **Web Service** on Render and connect your GitHub repository.
2. Set the Environment variables in your Render Dashboard:
   - `BOT_TOKEN`
   - `ADMIN_ID`
   - `SPORTS_API_URL` (Optional)
   - `SPORTS_API_KEY` (Optional)
   - `WEBHOOK_SECRET` (A secure random secret token string)
   - `RENDER_EXTERNAL_URL` (Your Render Web Service URL, e.g., `https://your-service.onrender.com`)
3. Deploy! The webhook initializes automatically on startup.
Citation: For all generated content, I want you to add citations at the end of each paragraph, like a sentence. [2025-12-28]

