from flask import Flask, render_template, request, jsonify
from collections import deque

app = Flask(__name__)
class HistoryDeque:

    def __init__(self, max_size=100):
        self.undo_stack = deque(maxlen=max_size)
        self.redo_stack = deque(maxlen=max_size)
        self.current_state = ""

    def register_action(self, text):
        if text == self.current_state:
            return False, "Texto repetido"
        self.undo_stack.append(self.current_state)
        self.current_state = text
        self.redo_stack.clear()
        return True, "Acción registrada"

    def undo(self):
        if not self.undo_stack:
            return False, "Nada para deshacer"
        self.redo_stack.append(self.current_state)
        self.current_state = self.undo_stack.pop()
        return True, "Deshecho"
    
    def redo(self):
        if not self.redo_stack:
            return False, "Nada para rehacer"
        self.undo_stack.append(self.current_state)
        self.current_state = self.redo_stack.pop()
        return True, "Rehecho"

    def get_state(self):
        historial = list(self.undo_stack)
        if self.current_state:
            historial.append(self.current_state)
        return {
            "estado_actual": self.current_state,
            "historial": historial
        }

history = HistoryDeque()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/estado')
def estado():
    return jsonify(history.get_state())

@app.route('/api/registrar', methods=['POST'])
def registrar():
    data = request.get_json()
    texto = data.get("texto")
    ok, mensaje = history.register_action(texto)
    response = history.get_state()
    response["mensaje"] = mensaje
    response["ok"] = ok
    return jsonify(response)

@app.route('/api/deshacer', methods=['POST'])
def deshacer():
    ok, mensaje = history.undo()
    response = history.get_state()
    response["mensaje"] = mensaje
    response["ok"] = ok
    return jsonify(response)

@app.route('/api/rehacer', methods=['POST'])
def rehacer():
    ok, mensaje = history.redo()
    response = history.get_state()
    response["mensaje"] = mensaje
    response["ok"] = ok
    return jsonify(response)

if __name__ == '__main__':
    app.run(debug=True)