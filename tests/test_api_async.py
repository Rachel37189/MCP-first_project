# tests/test_api_async.py
import pytest
import asyncio
from main import start_focus_session, update_focus_time_tool, send_focus_reminder, end_focus_session

@pytest.mark.asyncio
async def test_api_full_flow():
    res = await start_focus_session("async משימה", 1)
    assert "message" in res
    res2 = await update_focus_time_tool()
    assert "focus_time_minutes" in res2 or "message" in res2
    res3 = await send_focus_reminder()
    assert "reminder" in res3 or "message" in res3
    res4 = await end_focus_session()
    assert "message" in res4

@pytest.mark.asyncio
async def test_api_invalid_end():
    await end_focus_session()  # Ensure no session
    res = await end_focus_session()
    assert "message" in res
