from datetime import datetime
from unittest.mock import MagicMock, patch
import sys
import json
import os
import pytest
import psutil

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../Client')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../Server')))
from script import collect_host, collect_progress, token_get, save_logs, scrpt, Report, Progress



"""Info collection tests"""
@patch('script.datetime')
@patch('psutil.boot_time')
@patch('psutil.disk_usage')
@patch('psutil.virtual_memory')
@patch('psutil.cpu_percent')
def test_collect_host(MockCpuPercent, MockVirtualMemory, MockDiskUsage, MockBootTime, MockDateTimeNow):
    MockCpuPercent.return_value = 50.0
    MockVirtualMemory.return_value.percent = 30.0
    MockDiskUsage.return_value.percent = 70.0
    MockBootTime.return_value = 1000000.0
    MockDateTimeNow.datetime.now.return_value = datetime.fromtimestamp(1000100.0)
    MockDateTimeNow.datetime.fromtimestamp.side_effect = datetime.fromtimestamp

    report = collect_host('TEST')
    assert isinstance(report, Report)

    assert report.host == 'TEST'
    assert report.cpu == 50.0
    assert report.ram == 30.0
    assert report.disk == 70.0
    assert report.uptime == 100.0

@patch('script.open')
@patch('script.os.listdir')
@patch('script.datetime')
@patch('psutil.process_iter')
def test_collect_progress(MockProcessIter, MockDateTimeNow, MockListDir, MockOpen):
    MockProcess = MagicMock()
    MockProcess.name.return_value = 'pycharm'
    MockProcess.create_time.return_value = 1000000.0
    
    MockProcessIter.return_value = [MockProcess]
    MockDateTimeNow.datetime.now.return_value = datetime.fromtimestamp(1000100.0)
    MockDateTimeNow.datetime.fromtimestamp.side_effect = datetime.fromtimestamp
    MockListDir.return_value = ['test.py']
    MockOpen.return_value.__enter__.return_value.read.return_value = 'print("Hello World")\nprint("Test")\n'

    progress = collect_progress('TEST')
    assert isinstance(progress, Progress)

    assert progress.host == 'TEST'
    assert progress.process == 'pycharm'
    assert progress.time == 100.0
    assert progress.lines == 2

@patch('script.open')
@patch('script.os.listdir')
@patch('script.datetime')
@patch('psutil.process_iter')
def test_collect_progress_unknown_ide(MockProcessIter, MockDateTimeNow, MockListDir, MockOpen):
    MockProcess = MagicMock()
    MockProcess.name.return_value = 'TEST'
    MockProcess.create_time.return_value = 1000000.0
    
    MockProcessIter.return_value = [MockProcess]
    MockDateTimeNow.datetime.now.return_value = datetime.fromtimestamp(1000100.0)
    MockDateTimeNow.datetime.fromtimestamp.side_effect = datetime.fromtimestamp
    MockListDir.return_value = ['test.py']
    MockOpen.return_value.__enter__.return_value.read.return_value = 'print("Hello World")\nprint("Test")\n'

    progress = collect_progress('TEST')
    assert isinstance(progress, Progress)

    assert progress.host == 'TEST'
    assert progress.process == 'N/A'
    assert progress.time == 'N/A'
    assert progress.lines == 2

@patch('script.open')
@patch('script.os.listdir')
@patch('script.datetime')
@patch('psutil.process_iter')
def test_collect_progress_no_process(MockProcessIter, MockDateTimeNow, MockListDir, MockOpen):
    MockProcessIter.return_value = []
    MockDateTimeNow.datetime.now.return_value = datetime.fromtimestamp(1000100.0)
    MockDateTimeNow.datetime.fromtimestamp.side_effect = datetime.fromtimestamp
    MockListDir.return_value = ['test.py']
    MockOpen.return_value.__enter__.return_value.read.return_value = 'print("Hello World")\nprint("Test")\n'

    progress = collect_progress('TEST')
    assert isinstance(progress, Progress)

    assert progress.host == 'TEST'
    assert progress.process == 'N/A'
    assert progress.time == 'N/A'
    assert progress.lines == 2

@patch('script.open')
@patch('script.os.listdir')
@patch('script.datetime')
@patch('psutil.process_iter')
def test_collect_progress_multiple_files(MockProcessIter, MockDateTimeNow, MockListDir, MockOpen):
    MockProcess = MagicMock()
    MockProcess.name.return_value = 'pycharm'
    MockProcess.create_time.return_value = 1000000.0
        
    MockProcessIter.return_value = [MockProcess]
    MockDateTimeNow.datetime.now.return_value = datetime.fromtimestamp(1000100.0)
    MockDateTimeNow.datetime.fromtimestamp.side_effect = datetime.fromtimestamp
    MockListDir.return_value = ['test.py', 'test2.py', 'test3.py']
    MockOpen.return_value.__enter__.return_value.read.return_value = 'print("Hello World")\nprint("Test")\n'
    
    progress = collect_progress('TEST')
    assert isinstance(progress, Progress)
    
    assert progress.host == 'TEST'
    assert progress.process == 'pycharm'
    assert progress.time == 100.0
    assert progress.lines == 6

@patch('script.open')
@patch('script.os.listdir')
@patch('script.datetime')
@patch('psutil.process_iter')
def test_collect_progress_non_python(MockProcessIter, MockDateTimeNow, MockListDir, MockOpen):
    MockProcess = MagicMock()
    MockProcess.name.return_value = 'pycharm'
    MockProcess.create_time.return_value = 1000000.0
        
    MockProcessIter.return_value = [MockProcess]
    MockDateTimeNow.datetime.now.return_value = datetime.fromtimestamp(1000100.0)
    MockDateTimeNow.datetime.fromtimestamp.side_effect = datetime.fromtimestamp
    MockListDir.return_value = ['test.py', 'test2.cpp', 'test3.py']
    MockOpen.return_value.__enter__.return_value.read.return_value = 'print("Hello World")\nprint("Test")\n'
    
    progress = collect_progress('TEST')
    assert isinstance(progress, Progress)
    
    assert progress.host == 'TEST'
    assert progress.process == 'pycharm'
    assert progress.time == 100.0
    assert progress.lines == 4

"""Token request tests"""
@patch('script.requests.post')
def test_token_get_successful(MockPost):
    MockResponse = MagicMock()
    MockResponse.status_code = 200
    MockPost.return_value = MockResponse
    token = token_get('http://127.0.0.1:5000/', 'TEST')
    assert token.status_code == 200
    MockPost.assert_called_once_with('http://127.0.0.1:5000/auth?host=TEST&role=script')

@patch('script.requests.post')
def test_token_get_unsuccessful(MockPost):
    MockResponse = MagicMock()
    MockResponse.status_code = 401
    MockPost.return_value = MockResponse
    token = token_get('http://127.0.0.1:5000/', 'TEST')
    assert token.status_code == 401
    MockPost.assert_called_once_with('http://127.0.0.1:5000/auth?host=TEST&role=script')

def test_save_logs_clean(tmp_path, monkeypatch):
    report = Report('TEST', 50.0, 30.0, 70.0, 100.0)
    progress = Progress('TEST', 'pycharm', 100.0, 2)

    monkeypatch.chdir(tmp_path)
    save_logs(report, progress)

    assert os.path.exists('latestlogs_stats.txt')
    assert os.path.exists('latestlogs_progs.txt')

    with open('latestlogs_stats.txt', 'r', encoding="utf-8") as f:
        assert json.load(f) == report.__dict__
    with open('latestlogs_progs.txt', 'r', encoding="utf-8") as f:
        assert json.load(f) == progress.__dict__

""""Log saving tests"""
def test_save_logs_cache(tmp_path, monkeypatch):
    report = Report('TEST', 50.0, 30.0, 70.0, 100.0)
    progress = Progress('TEST', 'pycharm', 100.0, 2)

    monkeypatch.chdir(tmp_path)
    save_logs(report, progress)

    report = Report('TEST', 60.0, 30.0, 80.0, 120.0)
    progress = Progress('TEST', 'Code64.exe', 110.0, 2)

    save_logs(report, progress)

    assert os.path.exists('latestlogs_stats.txt')
    assert os.path.exists('latestlogs_progs.txt')

    with open('latestlogs_stats.txt', 'r', encoding="utf-8") as f:
        assert json.load(f) == report.__dict__
    with open('latestlogs_progs.txt', 'r', encoding="utf-8") as f:
        assert json.load(f) == progress.__dict__

"""POST tests"""
@patch('script.requests.post')
@patch('script.collect_progress')
@patch('script.collect_host')
def test_scrpt_clean(MockHost, MockProgress, MockPost, monkeypatch, tmp_path):
    MockHost.return_value = Report('TEST', 50.0, 30.0, 70.0, 100.0)
    MockProgress.return_value = Progress('TEST', 'pycharm', 100.0, 2)

    monkeypatch.chdir(tmp_path)

    MockResponse = MagicMock()
    MockResponse.status_code = 200
    MockPost.return_value = MockResponse

    MockToken = MagicMock()
    MockToken.status_code = 200
    MockToken.text = 'MagicMock'

    status = scrpt('http://127.0.0.1:5000/', MockToken, 'TEST')
    MockPost.assert_any_call(f'http://127.0.0.1:5000/client?token={MockToken.text}&data=stats', json=MockHost.return_value.__dict__)
    MockPost.assert_any_call(f'http://127.0.0.1:5000/client?token={MockToken.text}&data=prog', json=MockProgress.return_value.__dict__)
    assert status == [200, 200]
    assert os.path.exists('latestlogs_stats.txt') == False
    assert os.path.exists('latestlogs_progs.txt') == False

@patch('script.requests.post')
def test_scrpt_cache(MockPost, monkeypatch, tmp_path):
    report = Report('TEST', 50.0, 30.0, 70.0, 100.0)
    progress = Progress('TEST', 'pycharm', 100.0, 2)

    monkeypatch.chdir(tmp_path)
    save_logs(report, progress)

    MockResponse = MagicMock()
    MockResponse.status_code = 200
    MockPost.return_value = MockResponse

    MockToken = MagicMock()
    MockToken.status_code = 200
    MockToken.text = 'MagicMock'

    status = scrpt('http://127.0.0.1:5000/', MockToken, 'TEST')
    assert status == [200, 200]
    MockPost.assert_any_call(f'http://127.0.0.1:5000/client?token={MockToken.text}&data=stats', json=report.__dict__)
    MockPost.assert_any_call(f'http://127.0.0.1:5000/client?token={MockToken.text}&data=prog', json=progress.__dict__)
    assert os.path.exists('latestlogs_stats.txt') == False
    assert os.path.exists('latestlogs_progs.txt') == False

@patch('script.requests.post')
@patch('script.collect_progress')
def test_scrpt_cache_partial(MockProgress, MockPost, monkeypatch, tmp_path):
    MockProgress.return_value = Progress('TEST', 'pycharm', 100.0, 2)

    report = Report('TEST', 50.0, 30.0, 70.0, 100.0)
    progress = Progress('TEST', 'pycharm', 100.0, 2)

    monkeypatch.chdir(tmp_path)
    save_logs(report, progress)

    os.remove('latestlogs_progs.txt')

    assert os.path.exists('latestlogs_stats.txt') == True
    assert os.path.exists('latestlogs_progs.txt') == False

    MockResponse = MagicMock()
    MockResponse.status_code = 200
    MockPost.return_value = MockResponse

    MockToken = MagicMock()
    MockToken.status_code = 200
    MockToken.text = 'MagicMock'

    status = scrpt('http://127.0.0.1:5000/', MockToken, 'TEST')
    assert status == [200, 200]
    MockPost.assert_any_call(f'http://127.0.0.1:5000/client?token={MockToken.text}&data=stats', json=report.__dict__)
    MockPost.assert_any_call(f'http://127.0.0.1:5000/client?token={MockToken.text}&data=prog', json=progress.__dict__)
    assert os.path.exists('latestlogs_stats.txt') == False
    assert os.path.exists('latestlogs_progs.txt') == False

@patch('script.requests.post')
@patch('script.collect_progress')
@patch('script.collect_host')
def test_scrpt_unsuccessful_auth_clean(MockHost, MockProgress, MockPost, monkeypatch, tmp_path):
    MockHost.return_value = Report('TEST', 50.0, 30.0, 70.0, 100.0)
    MockProgress.return_value = Progress('TEST', 'pycharm', 100.0, 2)

    monkeypatch.chdir(tmp_path)

    MockResponse = MagicMock()
    MockResponse.status_code = 200
    MockPost.return_value = MockResponse

    MockToken = MagicMock()
    MockToken.status_code = 401
    MockToken.text = 'MagicMock'

    status = scrpt('http://127.0.0.1:5000/', MockToken, 'TEST')

    assert status == [401]

    assert os.path.exists('latestlogs_stats.txt')
    assert os.path.exists('latestlogs_progs.txt')

    with open('latestlogs_stats.txt', 'r', encoding="utf-8") as f:
        assert json.load(f) == MockHost.return_value.__dict__
    with open('latestlogs_progs.txt', 'r', encoding="utf-8") as f:
        assert json.load(f) == MockProgress.return_value.__dict__

    MockPost.assert_not_called()

@patch('script.requests.post')
@patch('script.collect_progress')
@patch('script.collect_host')
def test_scrpt_unsuccessful_auth_cache(MockHost, MockProgress, MockPost, monkeypatch, tmp_path):
    MockHost.return_value = Report('TEST', 50.0, 30.0, 70.0, 120.0)
    MockProgress.return_value = Progress('TEST', 'pycharm', 120.0, 2)

    report = Report('TEST', 50.0, 30.0, 70.0, 100.0)
    progress = Progress('TEST', 'pycharm', 100.0, 2)
    
    monkeypatch.chdir(tmp_path)
    save_logs(report, progress)

    MockResponse = MagicMock()
    MockResponse.status_code = 200
    MockPost.return_value = MockResponse

    MockToken = MagicMock()
    MockToken.status_code = 401
    MockToken.text = 'MagicMock'

    status = scrpt('http://127.0.0.1:5000/', MockToken, 'TEST')

    assert status == [401]

    assert os.path.exists('latestlogs_stats.txt')
    assert os.path.exists('latestlogs_progs.txt')

    with open('latestlogs_stats.txt', 'r', encoding="utf-8") as f:
        assert json.load(f) == MockHost.return_value.__dict__
    with open('latestlogs_progs.txt', 'r', encoding="utf-8") as f:
        assert json.load(f) == MockProgress.return_value.__dict__

    MockPost.assert_not_called()

@patch('script.requests.post')
@patch('script.collect_progress')
@patch('script.collect_host')
def test_scrpt_unsuccessful_report(MockHost, MockProgress, MockPost, monkeypatch, tmp_path):
    MockHost.return_value = Report('TEST', 50.0, 30.0, 70.0, 100.0)
    MockProgress.return_value = Progress('TEST', 'pycharm', 100.0, 2)

    monkeypatch.chdir(tmp_path)

    MockSuccessfulResponse = MagicMock()
    MockFailedResponse = MagicMock()
    MockSuccessfulResponse.status_code = 200
    MockFailedResponse.status_code = 400

    MockPost.side_effect = [MockFailedResponse, MockSuccessfulResponse]

    MockToken = MagicMock()
    MockToken.status_code = 200
    MockToken.text = 'MagicMock'

    status = scrpt('http://127.0.0.1:5000/', MockToken, 'TEST')

    assert status == [400, 200]

    assert os.path.exists('latestlogs_stats.txt')
    assert os.path.exists('latestlogs_progs.txt')

    with open('latestlogs_stats.txt', 'r', encoding="utf-8") as f:
        assert json.load(f) == MockHost.return_value.__dict__
    with open('latestlogs_progs.txt', 'r', encoding="utf-8") as f:
        assert json.load(f) == MockProgress.return_value.__dict__

    MockPost.assert_any_call(f'http://127.0.0.1:5000/client?token={MockToken.text}&data=stats', json=MockHost.return_value.__dict__)
    MockPost.assert_any_call(f'http://127.0.0.1:5000/client?token={MockToken.text}&data=prog', json=MockProgress.return_value.__dict__)

@patch('script.requests.post')
@patch('script.collect_progress')
@patch('script.collect_host')
def test_scrpt_unsuccessful_progress(MockHost, MockProgress, MockPost, monkeypatch, tmp_path):
    MockHost.return_value = Report('TEST', 50.0, 30.0, 70.0, 100.0)
    MockProgress.return_value = Progress('TEST', 'pycharm', 100.0, 2)

    monkeypatch.chdir(tmp_path)

    MockSuccessfulResponse = MagicMock()
    MockFailedResponse = MagicMock()
    MockSuccessfulResponse.status_code = 200
    MockFailedResponse.status_code = 400

    MockPost.side_effect = [MockSuccessfulResponse, MockFailedResponse]

    MockToken = MagicMock()
    MockToken.status_code = 200
    MockToken.text = 'MagicMock'

    status = scrpt('http://127.0.0.1:5000/', MockToken, 'TEST')

    assert status == [200, 400]

    assert os.path.exists('latestlogs_stats.txt')
    assert os.path.exists('latestlogs_progs.txt')

    with open('latestlogs_stats.txt', 'r', encoding="utf-8") as f:
        assert json.load(f) == MockHost.return_value.__dict__
    with open('latestlogs_progs.txt', 'r', encoding="utf-8") as f:
        assert json.load(f) == MockProgress.return_value.__dict__

    MockPost.assert_any_call(f'http://127.0.0.1:5000/client?token={MockToken.text}&data=stats', json=MockHost.return_value.__dict__)
    MockPost.assert_any_call(f'http://127.0.0.1:5000/client?token={MockToken.text}&data=prog', json=MockProgress.return_value.__dict__)

@patch('script.requests.post')
@patch('script.collect_progress')
@patch('script.collect_host')
def test_scrpt_unsuccessful_both(MockHost, MockProgress, MockPost, monkeypatch, tmp_path):
    MockHost.return_value = Report('TEST', 50.0, 30.0, 70.0, 100.0)
    MockProgress.return_value = Progress('TEST', 'pycharm', 100.0, 2)

    monkeypatch.chdir(tmp_path)

    MockFailedResponse = MagicMock()
    MockFailedResponse.status_code = 400

    MockPost.side_effect = [MockFailedResponse, MockFailedResponse]

    MockToken = MagicMock()
    MockToken.status_code = 200
    MockToken.text = 'MagicMock'

    status = scrpt('http://127.0.0.1:5000/', MockToken, 'TEST')

    assert status == [400, 400]

    assert os.path.exists('latestlogs_stats.txt')
    assert os.path.exists('latestlogs_progs.txt')

    with open('latestlogs_stats.txt', 'r', encoding="utf-8") as f:
        assert json.load(f) == MockHost.return_value.__dict__
    with open('latestlogs_progs.txt', 'r', encoding="utf-8") as f:
        assert json.load(f) == MockProgress.return_value.__dict__

    MockPost.assert_any_call(f'http://127.0.0.1:5000/client?token={MockToken.text}&data=stats', json=MockHost.return_value.__dict__)
    MockPost.assert_any_call(f'http://127.0.0.1:5000/client?token={MockToken.text}&data=prog', json=MockProgress.return_value.__dict__)

@patch('script.requests.post')
@patch('script.collect_progress')
@patch('script.collect_host')
def test_scrpt_unsuccessful_both_cache(MockHost, MockProgress, MockPost, monkeypatch, tmp_path):
    MockHost.return_value = Report('TEST', 50.0, 30.0, 70.0, 120.0)
    MockProgress.return_value = Progress('TEST', 'pycharm', 120.0, 2)

    report = Report('TEST', 50.0, 30.0, 70.0, 100.0)
    progress = Progress('TEST', 'pycharm', 100.0, 2)
    
    monkeypatch.chdir(tmp_path)
    save_logs(report, progress)

    MockFailedResponse = MagicMock()
    MockFailedResponse.status_code = 400

    MockPost.side_effect = [MockFailedResponse, MockFailedResponse]

    MockToken = MagicMock()
    MockToken.status_code = 200
    MockToken.text = 'MagicMock'

    status = scrpt('http://127.0.0.1:5000/', MockToken, 'TEST')

    assert status == [400, 400]

    assert os.path.exists('latestlogs_stats.txt')
    assert os.path.exists('latestlogs_progs.txt')

    with open('latestlogs_stats.txt', 'r', encoding="utf-8") as f:
        assert json.load(f) == MockHost.return_value.__dict__
    with open('latestlogs_progs.txt', 'r', encoding="utf-8") as f:
        assert json.load(f) == MockProgress.return_value.__dict__

    MockPost.assert_any_call(f'http://127.0.0.1:5000/client?token={MockToken.text}&data=stats', json=report.__dict__)
    MockPost.assert_any_call(f'http://127.0.0.1:5000/client?token={MockToken.text}&data=prog', json=progress.__dict__)