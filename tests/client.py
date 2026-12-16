import sys
import os
import pytest
import psutil

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../Client')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../Server')))
from script import collect_host, collect_progress, token_get, scrpt, Report, Progress
def test_collect_host():
    report = collect_host('TEST')
    assert isinstance(report, Report)

def test_collect_progress():
    progress = collect_progress('TEST')
    assert isinstance(progress, Progress)

def test_token_get():
    token = token_get('http://127.0.0.1:5000/', 'TEST')
    assert token.status_code == 200

def test_scrpt():
    token = token_get('http://127.0.0.1:5000/', 'TEST')
    scrpt('http://127.0.0.1:5000/', token, 'TEST')
    assert token.status_code == 200

