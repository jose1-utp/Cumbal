/**
 * Motor de Simulación de Máquinas de Turing (Monocinta y Multicinta)
 */

export class TuringMachine {
  /**
   * @param {Object} config - Definición formal de la MT en formato JSON
   * @param {number} config.numTapes - Cantidad de cintas (1 para monocinta, >= 2 para multicinta)
   * @param {string} config.blankSymbol - Símbolo blanco (por defecto "_")
   * @param {string} config.initialState - Estado inicial (ej. "q_par")
   * @param {string[]} config.acceptStates - Arreglo de estados de aceptación
   * @param {string[]} config.rejectStates - Arreglo de estados de rechazo (opcional)
   * @param {Array} config.transitions - Lista de reglas de transición
   * @param {number} maxSteps - Límite de seguridad para evitar bucles infinitos
   */
  constructor(config, maxSteps = 2000) {
    this.numTapes = config.numTapes || 1;
    this.blank = config.blankSymbol || "_";
    this.initialState = config.initialState;
    this.acceptStates = new Set(config.acceptStates || []);
    this.rejectStates = new Set(config.rejectStates || []);
    this.transitions = config.transitions || [];
    this.maxSteps = maxSteps;

    this.reset([]); 
  }

  /**
   * Inicializa o reinicia las cintas con las cadenas de entrada
   * @param {string[]} inputs - Arreglo de cadenas (una por cada cinta)
   */
  reset(inputs = []) {
    this.currentState = this.initialState;
    this.stepCount = 0;
    this.status = "RUNNING"; // "RUNNING" | "ACCEPTED" | "REJECTED" | "TIMEOUT"
    this.history = [];

    // Cada cinta es un Map<number, string> para soportar índice negativo y positivo infinito
    this.tapes = [];
    this.heads = [];

    for (let i = 0; i < this.numTapes; i++) {
      const tapeMap = new Map();
      const inputStr = inputs[i] || "";
      for (let pos = 0; pos < inputStr.length; pos++) {
        tapeMap.set(pos, inputStr[pos]);
      }
      this.tapes.push(tapeMap);
      this.heads.push(0); // Todos los cabezales inician en la posición 0
    }

    this._checkTerminalState();
    this._saveSnapshot("Estado inicial");
  }

  /**
   * Lee los símbolos actuales bajo todos los cabezales
   * @returns {string[]}
   */
  readHeads() {
    return this.tapes.map((tape, i) => {
      const headPos = this.heads[i];
      return tape.has(headPos) ? tape.get(headPos) : this.blank;
    });
  }

  /**
   * Ejecuta exactamente un paso de cómputo
   * @returns {Object} Snapshot del estado resultante
   */
  step() {
    if (this.status !== "RUNNING") {
      return this.getSnapshot();
    }

    if (this.stepCount >= this.maxSteps) {
      this.status = "TIMEOUT";
      return this._saveSnapshot("Límite máximo de pasos alcanzado (posible bucle infinito)");
    }

    const currentSymbols = this.readHeads();

    // Buscar transición aplicable: coincide estado actual y todos los símbolos leídos
    const rule = this.transitions.find(
      (t) =>
        t.from === this.currentState &&
        t.read.length === this.numTapes &&
        t.read.every((sym, idx) => sym === currentSymbols[idx])
    );

    if (!rule) {
      // Si no hay transición definida, la máquina se detiene y rechaza (a menos que ya esté en aceptación)
      this.status = this.acceptStates.has(this.currentState) ? "ACCEPTED" : "REJECTED";
      return this._saveSnapshot("Sin transición definida (Halt)");
    }

    // Aplicar escritura, movimiento y cambio de estado
    for (let i = 0; i < this.numTapes; i++) {
      const headPos = this.heads[i];
      const writeSym = rule.write[i];
      const moveDir = rule.move[i]; // "L", "R", "S"

      if (writeSym === this.blank) {
        this.tapes[i].delete(headPos);
      } else {
        this.tapes[i].set(headPos, writeSym);
      }

      if (moveDir === "R") this.heads[i] += 1;
      else if (moveDir === "L") this.heads[i] -= 1;
      // Si es "S" (Stay), el cabezal no se mueve
    }

    this.currentState = rule.to;
    this.stepCount += 1;
    this._checkTerminalState();

    const logMsg = `δ(${rule.from}, [${currentSymbols.join(",")}]) → (${rule.to}, [${rule.write.join(",")}], [${rule.move.join(",")}])`;
    return this._saveSnapshot(logMsg);
  }

  /**
   * Ejecuta toda la simulación hasta detenerse
   */
  runAll() {
    while (this.status === "RUNNING") {
      this.step();
    }
    return this.getSnapshot();
  }

  _checkTerminalState() {
    if (this.acceptStates.has(this.currentState)) {
      this.status = "ACCEPTED";
    } else if (this.rejectStates.has(this.currentState)) {
      this.status = "REJECTED";
    }
  }

  /**
   * Renderiza una ventana visible de cada cinta para la interfaz gráfica (Sebastián)
   */
  getVisibleTapes(padding = 5) {
    return this.tapes.map((tape, i) => {
      const head = this.heads[i];
      const keys = Array.from(tape.keys());
      const minIdx = Math.min(head - padding, ...(keys.length ? keys : [0]));
      const maxIdx = Math.max(head + padding, ...(keys.length ? keys : [0]));

      const cells = [];
      for (let pos = minIdx; pos <= maxIdx; pos++) {
        cells.push({
          index: pos,
          symbol: tape.has(pos) ? tape.get(pos) : this.blank,
          isHead: pos === head,
        });
      }
      return cells;
    });
  }

  _saveSnapshot(description) {
    const snap = {
      step: this.stepCount,
      state: this.currentState,
      status: this.status,
      heads: [...this.heads],
      visibleTapes: this.getVisibleTapes(),
      description,
    };
    this.history.push(snap);
    return snap;
  }

  getSnapshot() {
    return this.history[this.history.length - 1];
  }
}


export const ejemploMiguelParidad = {
  name: "Paridad de 1s (Monocinta - Miguel Ángel)",
  numTapes: 1,
  blankSymbol: "_",
  initialState: "q_par",
  acceptStates: ["q_aceptar"],
  rejectStates: ["q_rechazar"],
  transitions: [
    { from: "q_par", read: ["0"], to: "q_par", write: ["0"], move: ["R"] },
    { from: "q_par", read: ["1"], to: "q_impar", write: ["1"], move: ["R"] },
    { from: "q_par", read: ["_"], to: "q_aceptar", write: ["_"], move: ["S"] },
    { from: "q_impar", read: ["0"], to: "q_impar", write: ["0"], move: ["R"] },
    { from: "q_impar", read: ["1"], to: "q_par", write: ["1"], move: ["R"] },
    { from: "q_impar", read: ["_"], to: "q_rechazar", write: ["_"], move: ["S"] },
  ],
};