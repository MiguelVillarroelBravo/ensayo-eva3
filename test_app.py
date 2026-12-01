from app import app

def test_pagina_responde():
    r = app.test_client().get('/?input=hola')
    assert r.status_code == 200

def test_xss_se_escapa():
    r = app.test_client().get('/?input=<script>alert(1)</script>')
    assert '<script>' not in r.get_data(as_text=True)
