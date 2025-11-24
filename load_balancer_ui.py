from flask import Flask, jsonify, request, redirect, url_for, render_template_string
import requests
import threading
import time

app = Flask(__name__)

instances = [
    {"ip": "127.0.0.1", "port": 5001, "alive": True},
    {"ip": "127.0.0.1", "port": 5002, "alive": True},
    {"ip": "127.0.0.1", "port": 5003, "alive": True},
]

rr_index = 0

def check_instances():
    while True:
        for instance in instances:
            try:
                res = requests.get(f"http://{instance['ip']}:{instance['port']}/health", timeout=2)
                instance['alive'] = res.status_code == 200
            except:
                instance['alive'] = False
        time.sleep(5)

threading.Thread(target=check_instances, daemon=True).start()

@app.route("/health")
def lb_health():
    return jsonify({"instances": instances})

@app.route("/process")
def lb_process():
    global rr_index
    alive_instances = [i for i in instances if i['alive']]
    if not alive_instances:
        return jsonify({"error": "No active instances"}), 503
    instance = alive_instances[rr_index % len(alive_instances)]
    rr_index += 1
    try:
        res = requests.get(f"http://{instance['ip']}:{instance['port']}/process", timeout=5)
        return jsonify(res.json())
    except:
        instance['alive'] = False
        return jsonify({"error": "Instance failed"}), 500

# Modern Bootstrap UI
@app.route("/", methods=["GET"])
def ui():
    template = """
    <!doctype html>
    <html lang="en">
    <head>
      <meta charset="utf-8">
      <title>Load Balancer UI</title>
      <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body class="p-4">
      <div class="container">
        <h1 class="mb-4">Load Balancer Management</h1>

        <div class="card mb-4">
          <div class="card-header">Add Instance</div>
          <div class="card-body">
            <form method="POST" action="/add_instance" class="row g-3">
              <div class="col-auto">
                <input name="ip" class="form-control" placeholder="IP" required>
              </div>
              <div class="col-auto">
                <input name="port" type="number" class="form-control" placeholder="Port" required>
              </div>
              <div class="col-auto">
                <button type="submit" class="btn btn-primary mb-3">Add</button>
              </div>
            </form>
          </div>
        </div>

        <div class="card">
          <div class="card-header">Instances</div>
          <div class="card-body">
            <table class="table table-bordered table-hover">
              <thead>
                <tr>
                  <th>#</th>
                  <th>IP</th>
                  <th>Port</th>
                  <th>Status</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {% for idx, inst in instances %}
                <tr>
                  <td>{{ idx+1 }}</td>
                  <td>{{ inst.ip }}</td>
                  <td>{{ inst.port }}</td>
                  <td>
                    {% if inst.alive %}
                      <span class="badge bg-success">Alive</span>
                    {% else %}
                      <span class="badge bg-danger">Dead</span>
                    {% endif %}
                  </td>
                  <td>
                    <form method="POST" action="/remove_instance" style="display:inline;">
                      <input type="hidden" name="index" value="{{ idx }}">
                      <button type="submit" class="btn btn-sm btn-danger">Remove</button>
                    </form>
                  </td>
                </tr>
                {% endfor %}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </body>
    </html>
    """
    return render_template_string(template, instances=list(enumerate(instances)))

@app.route("/add_instance", methods=["POST"])
def add_instance():
    ip = request.form['ip']
    port = int(request.form['port'])
    instances.append({"ip": ip, "port": port, "alive": True})
    return redirect(url_for("ui"))

@app.route("/remove_instance", methods=["POST"])
def remove_instance():
    idx = int(request.form['index'])
    if 0 <= idx < len(instances):
        instances.pop(idx)
    return redirect(url_for("ui"))

if __name__ == "__main__":
    app.run(port=8080)
