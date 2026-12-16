import datetime
import os
import time
import json
import requests
import psutil

apps = ['pycharm64.exe', 'pycharm', 'devenv.exe', 'Code.exe', 'idea64.exe',
        'clion64.exe', 'eclipse.exe']

class Report:
    """Class of Report object, that contains system utils"""
    def __init__(self, hst, cpu, ram, disk, uptime):
        """Initialize Report object"""
        self.host = hst
        self.cpu = cpu
        self.ram = ram
        self.disk = disk
        self.uptime = uptime

class Progress:
    """Class of Progress object, that contains students progress"""
    def __init__(self, hst, process, tm, lines):
        """Initialize Progress object"""
        self.host = hst
        self.process = process
        self.time = tm
        self.lines = lines

url = 'http://127.0.0.1:5000/'

def collect_host(host):
    cpu = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory().percent
    disk = psutil.disk_usage('/').percent
    boot = psutil.boot_time()
    timern = datetime.datetime.now()
    uptime = (timern - datetime.datetime.fromtimestamp(boot)).total_seconds()
    return Report(host, cpu, ram, disk, uptime)

def collect_progress(host):
    found = 0
    for proc in psutil.process_iter(['pid', 'name']):
        if proc.info['name'] in apps:
            found = 1
            print(proc.info)
            p = psutil.Process(proc.pid)
            timern = datetime.datetime.now()
            apptime = (timern - datetime.datetime.fromtimestamp(p.create_time())).total_seconds()
            print(apptime)
            process = p.name()
            print(process)

    lines = 0
    for f in os.listdir('.'):
        if f.endswith('.py'):
            with open(f, 'r', encoding="utf-8") as f:
                cont = f.read()
                line_count = cont.count('\n')
                lines =+ line_count
    if found == 0:
        apptime = 'N/A'
        process = 'N/A'

    return Progress(host, process, apptime, lines)

def token_get(url, host):
    """Requests token"""
    print("Awaiting for authorization...")
    return requests.post(f'{url}auth?host={host}&role=script')

def scrpt(url, token, host):
    """Sends collected information to server"""
    report = collect_host(host)
    progress = collect_progress(host)
    if token.status_code != 200:
        print(f"Auth failed. Code: {token.status_code}\n"
                f"Writing logs to file.\n"
                f"Retrying connection in 10 seconds.")
        with open('latestlogs_stats.txt', 'w', encoding="utf-8") as f:
            f.write(json.dumps(report.__dict__))
        with open('latestlogs_progs.txt', 'w', encoding="utf-8") as f:
            f.write(json.dumps(progress.__dict__))
        time.sleep(10)
        token_get(url, host)
    elif token.status_code == 200:
        print(f"Auth successful. Code: {token.status_code}")
        if os.path.exists('latestlogs_stats.txt'):
            with open('latestlogs_stats.txt', 'r', encoding="utf-8") as f:
                data = json.load(f)
                report = Report(**data)
            os.remove('latestlogs_stats.txt')
            with open('latestlogs_progs.txt', 'r', encoding="utf-8") as f:
                data = json.load(f)
                progress = Progress(**data)
            os.remove('latestlogs_progs.txt')
        requests.post(f'{url}client?token={token.text}&data=stats',
                        json=report.__dict__)
        status = requests.post(f'{url}client?token={token.text}&data=prog',
                                json=progress.__dict__)
        if status.status_code != 200:
            print(f"Connection failed. Code: {status.status_code} \n"
                f"Reason: {status.reason}"
                f"Saving info to file...")
        time.sleep(10)

if __name__ == '__main__':
    for u in psutil.users():
            host = u.name

    print("Welcome to StatServ script! Please ensure that script "
      "is being run in directory, that contains .py files\n"
      "Now, please enter URL of the StatServ Server to continue. (format: http://(url):5000/)")
    
    url = input()
    token = token_get(url, host)
    while True:
        scrpt(url, token, host)