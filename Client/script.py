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
    def __init__(self, host, cpu, ram, disk, uptime):
        """Initialize Report object"""
        self.host = host
        self.cpu = cpu
        self.ram = ram
        self.disk = disk
        self.uptime = uptime

class Progress:
    """Class of Progress object, that contains students progress"""
    def __init__(self, host, process, time, lines):
        """Initialize Progress object"""
        self.host = host
        self.process = process
        self.time = time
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
    apptime = "N/A"
    process = "N/A"
    for proc in psutil.process_iter(['pid', 'name']):
        if proc.name() in apps:
            timern = datetime.datetime.now()
            apptime = (timern - datetime.datetime.fromtimestamp(proc.create_time())).total_seconds()
            process = proc.name()
            break

    lines = 0
    for f in os.listdir('.'):
        if f.endswith('.py'):
            with open(f, 'r', encoding="utf-8") as f:
                cont = f.read()
                line_count = cont.count('\n')
                lines += line_count

    return Progress(host, process, apptime, lines)

def token_get(url, host):
    """Requests token"""
    print("Awaiting for authorization...")
    return requests.post(f'{url}auth?host={host}&role=script')

def save_logs(report, progress):
    """Saves logs to file"""
    with open('latestlogs_stats.txt', 'w', encoding="utf-8") as f:
        f.write(json.dumps(report.__dict__))
    with open('latestlogs_progs.txt', 'w', encoding="utf-8") as f:
        f.write(json.dumps(progress.__dict__))

def scrpt(url, token, host):
    """Sends collected information to server"""
    if token.status_code != 200:
        save_logs(collect_host(host), collect_progress(host))
        return [token.status_code]
    
    if os.path.exists('latestlogs_stats.txt'):
        with open('latestlogs_stats.txt', 'r', encoding="utf-8") as f:
            data = json.load(f)
            report = Report(**data)
    else:
        report = collect_host(host)
    if os.path.exists('latestlogs_progs.txt'):
        with open('latestlogs_progs.txt', 'r', encoding="utf-8") as f:
            data = json.load(f)
            progress = Progress(**data)
    else:
        progress = collect_progress(host)

    print(f"Auth successful. Code: {token.status_code}")

    report_status = requests.post(f'{url}client?token={token.text}&data=stats',
                    json=report.__dict__)

    progress_status = requests.post(f'{url}client?token={token.text}&data=prog',
                            json=progress.__dict__)
    
    if report_status.status_code != 200 or progress_status.status_code != 200:
        if os.path.exists('latestlogs_stats.txt') or os.path.exists('latestlogs_progs.txt'):
            save_logs(collect_host(host), collect_progress(host))
        else: 
            save_logs(report, progress)
    else:
        if os.path.exists('latestlogs_stats.txt'):
            os.remove('latestlogs_stats.txt')
        if os.path.exists('latestlogs_progs.txt'):
            os.remove('latestlogs_progs.txt')

    return [report_status.status_code, progress_status.status_code]  

if __name__ == '__main__':
    for u in psutil.users():
            host = u.name

    print("Welcome to StatServ script! Please ensure that script "
      "is being run in directory, that contains .py files\n"
      "Now, please enter URL of the StatServ Server to continue. (format: http://(url):5000/)")
    
    url = input()
    token = token_get(url, host)
    while True:
        status = scrpt(url, token, host)
        if 200 not in status:
            print(f"POST failed. Codes: {status}\n"
                    f"Writing logs to file.\n"
                    f"Retrying connection in 10 seconds.")
            token = token_get(url, host)
        time.sleep(10)