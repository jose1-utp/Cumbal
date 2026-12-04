import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, CheckButtons, TextBox

# ==========================================
# CONSTANTES
# ==========================================
g = 9.77  # m/s² (según la guía)
v0_init = 20.0
theta_init = 37.0
y0_init = 0.0

# ==========================================
# FIGURA Y PANEL IZQUIERDO (CONFIGURACIÓN)
# ==========================================
fig = plt.figure(figsize=(16, 9))
fig.patch.set_facecolor('#f4f4f4')
plt.subplots_adjust(left=0.28, bottom=0.30, right=0.95, top=0.90)

# Fondo azul del panel izquierdo
ax_left = fig.add_axes([0.02, 0.02, 0.24, 0.92])
ax_left.set_xticks([]); ax_left.set_yticks([])
ax_left.set_facecolor('#87ceeb')

# Título y subtítulo del panel (Dividido en dos líneas y centrado)
fig.text(0.14, 0.88, 'Configuración del\nLanzamiento', ha='center', va='center',
         fontsize=13, fontweight='bold', color='black')
fig.text(0.14, 0.80, 'Usa los deslizadores o escribe\nel valor en la casilla.', ha='center', va='center',
         fontsize=9, color='black')

# --- Función auxiliar estricta para crear los controles ---
def crear_control(y_slider, label, valinit, valmin, valmax, valfmt):
    # 1. Deslizador (Slider) en la base
    ax_sl = fig.add_axes([0.05, y_slider, 0.18, 0.02])
    sl = Slider(ax_sl, '', valmin, valmax, valinit=valinit, color='#333', valfmt='%'+valfmt)
    sl.valtext.set_visible(False) # Ocultamos el texto flotante del slider
    
    # 2. Cuadro de texto (TextBox) un poco más arriba
    ax_tb = fig.add_axes([0.05, y_slider + 0.04, 0.18, 0.03])
    tb = TextBox(ax_tb, '', initial=format(valinit, valfmt))
    
    # 3. Etiqueta (Label) más arriba del TextBox
    fig.text(0.05, y_slider + 0.09, label, fontsize=10, fontweight='bold', color='black')
    return tb, sl

# Crear los 4 controles con espaciado uniforme (ya no tocan el fondo)
tb_v0, s_v0 = crear_control(0.62, 'Velocidad inicial (m/s)', v0_init, 1, 50, '.1f')
tb_theta, s_theta = crear_control(0.46, 'Ángulo (grados)', theta_init, 0, 90, '.1f')
tb_y0, s_y0 = crear_control(0.30, 'Altura inicial (m)', y0_init, 0, 50, '.1f')
tb_time, s_time = crear_control(0.14, 'Tiempo (s)', 0.0, 0, 10, '.2f')

# Botón de Vectores (Subido y con margen respecto al borde)
ax_check_vel = fig.add_axes([0.05, 0.04, 0.18, 0.04])
ax_check_vel.set_facecolor('#87ceeb')
check_vel = CheckButtons(ax_check_vel, ['Mostrar Vectores'], [True])
state = {'vel': True}

def toggle_check(label):
    state['vel'] = not state['vel']
    update_plot(None)
check_vel.on_clicked(toggle_check)

# ==========================================
# TÍTULO SUPERIOR PRINCIPAL
# ==========================================
fig.text(0.62, 0.95, 'Simulador del Movimiento Parabólico', ha='center', va='center', fontsize=16, fontweight='bold', color='#1a237e')

# ==========================================
# PANEL DERECHO: GRÁFICA
# ==========================================
ax_plot = fig.add_axes([0.33, 0.40, 0.62, 0.50])
ax_plot.set_facecolor('#e8f5e9')
ax_plot.grid(True, linestyle='--', alpha=0.7)
ax_plot.set_xlabel('Posición horizontal x (m)', fontweight='bold')
ax_plot.set_ylabel('Posición vertical y (m)', fontweight='bold')

# Elementos dinámicos de la gráfica
line_traj, = ax_plot.plot([], [], 'b-', linewidth=2)
dot_proj, = ax_plot.plot([], [], 'ro', markersize=8)
dot_launch, = ax_plot.plot([], [], 'go', markersize=6)
dot_land, = ax_plot.plot([], [], 'ko', markersize=6)

# Texto informativo dentro de la gráfica
text_info = ax_plot.text(0.02, 0.98, "", transform=ax_plot.transAxes, va='top', ha='left', fontsize=9, bbox=dict(facecolor='white', alpha=0.85, edgecolor='gray', boxstyle='round,pad=0.4'))

# Flechas de velocidad
arrow_vx = ax_plot.annotate('', xy=(0,0), xytext=(0,0), arrowprops=dict(arrowstyle='->', color='blue', lw=1.8))
arrow_vy = ax_plot.annotate('', xy=(0,0), xytext=(0,0), arrowprops=dict(arrowstyle='->', color='green', lw=1.8))
arrow_v  = ax_plot.annotate('', xy=(0,0), xytext=(0,0), arrowprops=dict(arrowstyle='->', color='red', lw=2.2))
label_vx = ax_plot.text(0, 0, 'vx', color='blue', fontsize=9, fontweight='bold')
label_vy = ax_plot.text(0, 0, 'vy', color='green', fontsize=9, fontweight='bold')
label_v  = ax_plot.text(0, 0, 'v', color='red', fontsize=10, fontweight='bold')

# ==========================================
# PANEL INFERIOR: RESULTADOS
# ==========================================
ax_res = fig.add_axes([0.33, 0.02, 0.62, 0.28])
ax_res.axis('off')
rect_res = plt.Rectangle((0, 0), 1, 1, transform=ax_res.transAxes, facecolor='white', edgecolor='gray', alpha=0.95, linewidth=1.5)
ax_res.add_patch(rect_res)

res_title = ax_res.text(0.5, 0.90, "RESULTADOS DEL MOVIMIENTO PARABÓLICO", ha='center', va='center', fontsize=12, fontweight='bold', color='#1a237e')
res_col1 = ax_res.text(0.05, 0.70, "", ha='left', va='center', fontsize=10, family='monospace')
res_col2 = ax_res.text(0.52, 0.70, "", ha='left', va='center', fontsize=10, family='monospace')
res_col3 = ax_res.text(0.05, 0.40, "", ha='left', va='center', fontsize=10, family='monospace')
res_col4 = ax_res.text(0.52, 0.40, "", ha='left', va='center', fontsize=10, family='monospace')
res_col5 = ax_res.text(0.05, 0.10, "", ha='left', va='center', fontsize=10, family='monospace')
res_col6 = ax_res.text(0.52, 0.10, "", ha='left', va='center', fontsize=10, family='monospace')

# ==========================================
# FUNCIÓN DE ACTUALIZACIÓN PRINCIPAL
# ==========================================
is_updating = False 

def update_plot(val):
    global is_updating
    if is_updating: return
    is_updating = True

    v0 = s_v0.val
    theta_deg = s_theta.val
    theta = np.radians(theta_deg)
    y0 = s_y0.val
    t_actual = s_time.val

    # --- Cálculos cinemáticos ---
    v0x = v0 * np.cos(theta)
    v0y = v0 * np.sin(theta)

    # Tiempo de vuelo
    t_flight = (v0y + np.sqrt(max(0, v0y**2 + 2*g*y0))) / g
    if t_flight <= 0: t_flight = 1e-5

    # Actualizar límite del slider de tiempo
    if t_flight > s_time.valmax or t_flight < s_time.valmax:
        s_time.valmax = t_flight
        s_time.ax.set_xlim(0, t_flight)

    if t_actual > t_flight:
        t_actual = t_flight
        s_time.set_val(t_actual)

    # Posición y velocidad en el tiempo actual
    x = v0x * t_actual
    y = y0 + v0y * t_actual - 0.5 * g * t_actual**2
    vx = v0x
    vy = v0y - g * t_actual

    # Altura máxima
    if v0y > 0:
        t_max = v0y / g
        y_max = y0 + (v0y**2) / (2 * g)
    else:
        t_max = 0.0
        y_max = y0

    range_x = v0x * t_flight

    # --- Actualizar gráfica ---
    t_arr = np.linspace(0, t_flight, 200)
    x_arr = v0x * t_arr
    y_arr = y0 + v0y * t_arr - 0.5 * g * t_arr**2
    
    line_traj.set_data(x_arr, y_arr)
    dot_proj.set_data([x], [y])
    dot_launch.set_data([0], [y0])
    dot_land.set_data([range_x], [0])

    x_lim = max(range_x, 1) * 1.1
    y_lim = max(y_max, y0, 1) * 1.2
    ax_plot.set_xlim(-0.05*x_lim, x_lim)
    ax_plot.set_ylim(min(0, y0) - 0.1*y_lim, y_lim)

    # --- Vectores de Velocidad ---
    if state['vel']:
        escala = max(range_x, 1) / max(v0, 1) * 0.15
        
        arrow_vx.set_position((x, y)); arrow_vx.xy = (x + vx*escala, y)
        label_vx.set_position((x + vx*escala*1.05, y))
        
        arrow_vy.set_position((x, y)); arrow_vy.xy = (x, y + vy*escala)
        label_vy.set_position((x, y + vy*escala*1.05))
        
        arrow_v.set_position((x, y)); arrow_v.xy = (x + vx*escala, y + vy*escala)
        label_v.set_position((x + vx*escala*0.8, y + vy*escala*0.8))
        
        for arr in [arrow_vx, arrow_vy, arrow_v, label_vx, label_vy, label_v]:
            arr.set_visible(True)
    else:
        for arr in [arrow_vx, arrow_vy, arrow_v, label_vx, label_vy, label_v]:
            arr.set_visible(False)

    # --- Texto en gráfica y resultados ---
    eq_a = -g / (2 * v0**2 * np.cos(theta)**2) if abs(np.cos(theta)) > 1e-9 else 0
    eq_b = np.tan(theta) if abs(np.cos(theta)) > 1e-9 else 0
    eq_str = "y = {:.4f}x² + {:.4f}x + {:.4f}".format(eq_a, eq_b, y0) if abs(np.cos(theta)) > 1e-9 else "Vertical"
    
    info = "Tiempo = {:.2f} s\nX = {:.2f} m   Y = {:.2f} m\nVx = {:.2f} m/s   Vy = {:.2f} m/s\nAlcance = {:.2f} m".format(t_actual, x, y, vx, vy, range_x)
    text_info.set_text(info)

    res_col1.set_text("Velocidad inicial : {:.1f} m/s\nComponente v0x    : {:.2f} m/s".format(v0, v0x))
    res_col2.set_text("Ángulo            : {:.1f}°\nComponente v0y    : {:.2f} m/s".format(theta_deg, v0y))
    res_col3.set_text("Tiempo de vuelo   : {:.2f} s\nTiempo a altura máx: {:.2f} s".format(t_flight, t_max))
    res_col4.set_text("Altura inicial    : {:.1f} m\nAltura máxima     : {:.2f} m".format(y0, y_max))
    res_col5.set_text("Alcance horizontal: {:.2f} m".format(range_x))
    res_col6.set_text("Ecuación: {}".format(eq_str))

    fig.canvas.draw_idle()
    is_updating = False

# ==========================================
# LÓGICA DE TEXTO Y SLIDERS
# ==========================================
def sync_and_update(slider, textbox, valfmt, text_val):
    try:
        val = float(text_val)
        val = np.clip(val, slider.valmin, slider.valmax)
        slider.set_val(val)
        textbox.set_val(format(val, valfmt))
    except ValueError:
        textbox.set_val(format(slider.val, valfmt))

tb_v0.on_submit(lambda text: sync_and_update(s_v0, tb_v0, '.1f', text))
tb_theta.on_submit(lambda text: sync_and_update(s_theta, tb_theta, '.1f', text))
tb_y0.on_submit(lambda text: sync_and_update(s_y0, tb_y0, '.1f', text))
tb_time.on_submit(lambda text: sync_and_update(s_time, tb_time, '.2f', text))

def slider_changed(val, slider, textbox, valfmt):
    if not is_updating:
        textbox.set_val(format(slider.val, valfmt))
        update_plot(val)

s_v0.on_changed(lambda val: slider_changed(val, s_v0, tb_v0, '.1f'))
s_theta.on_changed(lambda val: slider_changed(val, s_theta, tb_theta, '.1f'))
s_y0.on_changed(lambda val: slider_changed(val, s_y0, tb_y0, '.1f'))
s_time.on_changed(lambda val: slider_changed(val, s_time, tb_time, '.2f'))

# Inicializar simulación
update_plot(None)
plt.show()