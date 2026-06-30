from fastapi.responses import HTMLResponse


def render_home() -> str:
    return '''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Question App</title>
  <style>
    body { font-family: system-ui, sans-serif; margin: 2rem; }
    textarea { width: 100%; max-width: 600px; min-height: 120px; }
    button, .button-link { margin-top: 0.75rem; padding: 0.75rem 1.25rem; border: none; border-radius: 0.5rem; background: #2563eb; color: white; text-decoration: none; display: inline-block; cursor: pointer; }
    .button-link { line-height: 1.5; }
    button:hover, .button-link:hover { background: #1d4ed8; }
    .section { margin-top: 1.5rem; }
    pre { white-space: pre-wrap; word-break: break-word; background: #f9fafb; padding: 1rem; border-radius: 0.75rem; }
  </style>
</head>
<body>
  <h1>Ask a Question</h1>
  <form id="question-form">
    <label for="question-input">Your question:</label><br />
    <textarea id="question-input" name="question" placeholder="Type your question here..."></textarea><br />
    <button type="submit">Submit</button>
    <button class="button-link" id="load-history" type="button">History</button>
  </form>

  <div class="section">
    <h2>Result</h2>
    <pre id="result">Your answer will appear here.</pre>
  </div>

  <div class="section">
    <h2>History</h2>
    <pre id="history">Click History to load previous responses.</pre>
  </div>

  <script>
    const form = document.getElementById('question-form');
    const resultNode = document.getElementById('result');
    const historyNode = document.getElementById('history');
    const historyButton = document.getElementById('load-history');

    function renderResult(json) {
      if (json.error) {
        return `Error: ${json.error}\n\nQuestion:\n${json.question}\n\nResponse:\n${json.response || '[no response]'}`;
      }
      return `Question:\n${json.question}\n\nResponse:\n${json.response}`;
    }

    function renderHistory(json) {
      if (!json.history || json.history.length === 0) {
        return 'No history found.';
      }
      return json.history.map(item => {
        const when = item.created_at || 'unknown';
        const errorLine = item.error ? `\nError: ${item.error}` : '';
        return `- ${when}\nQ: ${item.question}\nA: ${item.response}${errorLine}`;
      }).join('\n\n');
    }

    form.addEventListener('submit', async (event) => {
      event.preventDefault();
      const question = document.getElementById('question-input').value.trim();
      if (!question) {
        resultNode.textContent = 'Please enter a question before submitting.';
        return;
      }

      const formData = new FormData();
      formData.append('question', question);

      try {
        const response = await fetch('/submit', {
          method: 'POST',
          body: formData,
        });
        const json = await response.json();
        resultNode.textContent = renderResult(json);
      } catch (error) {
        resultNode.textContent = 'Submit failed: ' + error;
      }
    });

    historyButton.addEventListener('click', async () => {
      try {
        const response = await fetch('/history');
        const json = await response.json();
        historyNode.textContent = renderHistory(json);
      } catch (error) {
        historyNode.textContent = 'Load history failed: ' + error;
      }
    });
  </script>
</body>
</html>'''


def render_result(question: str, answer: str, error: str | None) -> str:
    escaped_question = question.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    escaped_answer = answer.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    error_html = f'<p style="color:red;">{error}</p>' if error else ''

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Question Submitted</title>
</head>
<body>
  <h1>Question Submitted</h1>
  <p>Your question was received and saved to MongoDB.</p>
  {error_html}
  <h2>AI Response</h2>
  <pre>{escaped_answer}</pre>
  <h2>Your Question</h2>
  <pre>{escaped_question}</pre>
  <p><a href="/">Ask another question</a></p>
  <p><a href="/questions">History</a></p>
</body>
</html>'''


def render_history(rows: list[str]) -> str:
    rows_html = '\n'.join(rows) if rows else '<tr><td colspan="4">No questions found.</td></tr>'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Stored Questions</title>
  <style>
    body { font-family: system-ui, sans-serif; margin: 2rem; }
    table { width: 100%; border-collapse: collapse; margin-top: 1rem; }
    th, td { border: 1px solid #d1d5db; padding: 0.75rem; text-align: left; }
    th { background: #f3f4f6; }
    tr:nth-child(even) { background: #f9fafb; }
    .button-link { display: inline-block; margin-top: 1rem; padding: 0.75rem 1.25rem; border-radius: 0.5rem; background: #2563eb; color: white; text-decoration: none; }
    .button-link:hover { background: #1d4ed8; }
  </style>
</head>
<body>
  <h1>Stored Questions</h1>
  <table>
    <thead>
      <tr>
        <th>Created At</th>
        <th>Question</th>
        <th>Response</th>
        <th>Error</th>
      </tr>
    </thead>
    <tbody>
      {rows_html}
    </tbody>
  </table>
  <a class="button-link" href="/">Back to ask page</a>
</body>
</html>'''
