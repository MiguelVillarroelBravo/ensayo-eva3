import logging
from flask import Flask, request, Response
from markupsafe import escape
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

REQUESTS = Counter('http_requests_total', 'Total de peticiones HTTP', ['path'])
XSS_ATTEMPTS = Counter('xss_attempts_total', 'Intentos de XSS detectados')

@app.after_request
def cabeceras_seguras(resp):
    resp.headers['Content-Security-Policy'] = "default-src 'none'"
    resp.headers['X-Content-Type-Options'] = 'nosniff'
    resp.headers['X-Frame-Options'] = 'DENY'
    resp.headers['Referrer-Policy'] = 'no-referrer'
    resp.headers['Permissions-Policy'] = 'geolocation=()'
    resp.headers['Cache-Control'] = 'no-store'
    return resp

@app.route('/')
def index():
    REQUESTS.labels(path='/').inc()
    user_input = request.args.get('input', '')
    if '<' in user_input or '>' in user_input:
        XSS_ATTEMPTS.inc()
        app.logger.warning('Posible XSS desde %s: %r', request.remote_addr, user_input)
    # CORRECCIÓN: la entrada del usuario se escapa antes de insertarla en el HTML
    return f'<h1>{escape(user_input)}</h1>'

@app.route('/metrics')
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)

if __name__ == "__main__":
    app.run()
