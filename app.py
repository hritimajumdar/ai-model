import os
from datetime import datetime
from pathlib import Path

from bson import ObjectId
from fastapi import FastAPI, Form, Body
from fastapi.responses import HTMLResponse, JSONResponse

from db import questions_collection
from gemini_client import get_response
from views import render_home, render_history, render_result

app = FastAPI()

@app.get('/', response_class=HTMLResponse)
def read_root() -> str:
    html_path = Path(__file__).resolve().parent / 'model.html'
    if html_path.exists():
        return HTMLResponse(content=html_path.read_text(encoding='utf-8'))
    return render_home()

@app.post('/submit', response_class=JSONResponse)
def submit_question(question: str = Form(...)) -> JSONResponse:
    response_text, error_message = get_response(question)
    created_at = datetime.utcnow()
    if error_message is None:
        questions_collection.insert_one({
            'question': question,
            'response': response_text,
            'error': error_message,
            'created_at': created_at,
        })
    return JSONResponse(content={
        'question': question,
        'response': response_text,
        'error': error_message,
        'created_at': created_at.isoformat() + 'Z',
    })

@app.get('/history', response_class=JSONResponse)
def history(page: int = 1, page_size: int = 3) -> JSONResponse:
    if page < 1:
        page = 1
    if page_size < 1:
        page_size = 3
    # prevent excessively large page sizes
    page_size = min(page_size, 50)

    total = questions_collection.count_documents({})
    skip = (page - 1) * page_size
    cursor = questions_collection.find().sort('created_at', -1).skip(skip).limit(page_size)

    history_list = []
    for item in cursor:
        history_list.append({
            '_id': str(item.get('_id')) if item.get('_id') else '',
            'question': item.get('question', ''),
            'response': item.get('response', ''),
            'error': item.get('error', ''),
        })

    has_next = (skip + page_size) < total
    return JSONResponse(content={
        'history': history_list,
        'page': page,
        'page_size': page_size,
        'has_next': has_next,
        'total': total,
    })

@app.get('/history/item/{item_id}', response_class=JSONResponse)
def history_item(item_id: str) -> JSONResponse:
    try:
        _id = ObjectId(item_id)
    except Exception:
        return JSONResponse(status_code=400, content={'error': 'Invalid id'})

    item = questions_collection.find_one({'_id': _id})
    if not item:
        return JSONResponse(status_code=404, content={'error': 'Item not found'})

    return JSONResponse(content={
        'question': item.get('question', ''),
    })


@app.put('/history/item/{item_id}', response_class=JSONResponse)
def update_history_item(item_id: str, payload: dict = Body(...)) -> JSONResponse:
    try:
        _id = ObjectId(item_id)
    except Exception:
        return JSONResponse(status_code=400, content={'error': 'Invalid id'})

    updated_response = payload.get('response', '')
    if not isinstance(updated_response, str):
        return JSONResponse(status_code=400, content={'error': 'Invalid response'})

    result = questions_collection.update_one(
        {'_id': _id},
        {'$set': {'response': updated_response, 'error': None}}
    )
    if result.matched_count == 0:
        return JSONResponse(status_code=404, content={'error': 'Item not found'})

    return JSONResponse(content={'success': True, 'response': updated_response})


@app.get('/questions', response_class=HTMLResponse)
def list_questions() -> str:
    items = questions_collection.find().sort('created_at', -1).limit(20)
    rows = []
    for item in items:
        question_text = item.get('question', '')
        response_text = item.get('response', '')
        error_text = item.get('error', '')
        created = item.get('created_at')
        created_text = created.strftime('%Y-%m-%d %H:%M:%S UTC') if created else 'unknown'
        safe_question = question_text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        safe_response = response_text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        safe_error = error_text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        row = f'<tr><td>{created_text}</td><td>{safe_question}</td><td>{safe_response}</td><td>{safe_error}</td></tr>'
        rows.append(row)
    return render_history(rows)
