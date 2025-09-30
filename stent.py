import streamlit as st
import matplotlib.pyplot as plt
import numpy as np
import math

# ==========================
# АНАТОМИЧЕСКИЕ ДАННЫЕ
# ==========================

def create_anatomical_vasculature():
    # Правая коронарная артерия (ПКА)
    rca_points = [
        (350, 150), (340, 180), (330, 210), (320, 240),
        (310, 270), (320, 300), (340, 320), (360, 340),
        (380, 360), (400, 370), (420, 380), (440, 390),
        (460, 400), (480, 410), (500, 420), (520, 430),
        (540, 440), (560, 450), (580, 460), (600, 470),
        (620, 480), (640, 490)
    ]
    
    # Левая коронарная артерия (общий ствол)
    left_main_points = [
        (650, 150), (650, 180), (645, 200), (640, 220)
    ]
    
    # Передняя нисходящая (ПНА)
    lad_points = [
        (640, 220), (630, 250), (620, 280), (610, 310),
        (600, 340), (590, 370), (580, 400), (570, 430),
        (560, 460), (550, 490), (540, 520), (530, 550),
        (520, 580), (510, 610), (500, 640), (490, 670)
    ]
    
    # Огибающая (ОА)
    lcx_points = [
        (640, 220), (660, 240), (680, 260), (700, 280),
        (720, 300), (740, 320), (760, 340), (780, 360),
        (800, 380), (820, 400), (840, 420), (860, 440),
        (880, 460)
    ]
    
    return {
        "rca": {"points": rca_points, "name": "Правая коронарная (ПКА)", "color": "tab:blue"},
        "lad": {"points": lad_points, "name": "Передняя нисходящая (ПНА)", "color": "tab:cyan"},
        "lcx": {"points": lcx_points, "name": "Огибающая (ОА)", "color": "tab:blue"},
        "left_main": {"points": left_main_points, "name": "Общий ствол ЛКА", "color": "tab:blue"}
    }

# Бляшки: [артерия, позиция (0-1), толщина (0-1), тяжесть (1-3)]
PLAQUES = [
    ("rca", 0.3, 0.6, 2),
    ("rca", 0.6, 0.8, 3),
    ("lad", 0.4, 0.5, 1),
    ("lcx", 0.5, 0.7, 2),
    ("left_main", 0.3, 0.9, 3)
]

# ==========================
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ==========================

def interpolate_path(points, t):
    """Возвращает (x, y) на пути по параметру t ∈ [0, 1]"""
    if t <= 0:
        return points[0]
    if t >= 1:
        return points[-1]
    
    # Вычисляем длины сегментов
    lengths = []
    for i in range(len(points) - 1):
        x1, y1 = points[i]
        x2, y2 = points[i+1]
        lengths.append(math.hypot(x2 - x1, y2 - y1))
    
    total = sum(lengths)
    target = t * total
    current = 0
    
    for i, seg_len in enumerate(lengths):
        if current + seg_len >= target:
            seg_t = (target - current) / seg_len
            x = points[i][0] + (points[i+1][0] - points[i][0]) * seg_t
            y = points[i][1] + (points[i+1][1] - points[i][1]) * seg_t
            return (x, y)
        current += seg_len
    return points[-1]

def get_plaque_position(artery_key, t, vasculature):
    return interpolate_path(vasculature[artery_key]["points"], t)

def draw_heart(ax):
    # Основа сердца
    theta = np.linspace(0, 2 * np.pi, 100)
    x_heart = 500 + 60 * np.cos(theta) * (1 - 0.3 * np.sin(theta))
    y_heart = 300 + 80 * np.sin(theta)
    ax.fill(x_heart, y_heart, color='#8B0000', alpha=0.6, zorder=0)

# ==========================
# STREAMLIT ИНТЕРФЕЙС
# ==========================

st.set_page_config(page_title="Стентирование в Streamlit", layout="wide")
st.title("🫀 Симуляция коронарного стентирования")
st.markdown("Образовательный инструмент для кардиологов и студентов")

# Инициализация состояния
if "selected_artery" not in st.session_state:
    st.session_state.selected_artery = "rca"
if "catheter_position" not in st.session_state:
    st.session_state.catheter_position = 0.0
if "balloon_inflated" not in st.session_state:
    st.session_state.balloon_inflated = False
if "inflation_progress" not in st.session_state:
    st.session_state.inflation_progress = 0.0
if "stent_deployed" not in st.session_state:
    st.session_state.stent_deployed = False
if "message" not in st.session_state:
    st.session_state.message = ""
if "game_state" not in st.session_state:
    st.session_state.game_state = "playing"

# Получаем данные
vasculature = create_anatomical_vasculature()
current_artery = vasculature[st.session_state.selected_artery]

# ==========================
# УПРАВЛЕНИЕ
# ==========================

col1, col2 = st.columns([1, 3])

with col1:
    st.subheader("Управление")
    
    # Выбор артерии
    artery_options = {
        "rca": "1. Правая коронарная (ПКА)",
        "lad": "2. Передняя нисходящая (ПНА)",
        "lcx": "3. Огибающая (ОА)",
        "left_main": "4. Общий ствол ЛКА"
    }
    selected_label = st.radio(
        "Выберите артерию для стентирования:",
        options=list(artery_options.keys()),
        format_func=lambda x: artery_options[x],
        index=list(artery_options.keys()).index(st.session_state.selected_artery)
    )
    
    if selected_label != st.session_state.selected_artery:
        st.session_state.selected_artery = selected_label
        st.session_state.catheter_position = 0.0
        st.session_state.balloon_inflated = False
        st.session_state.inflation_progress = 0.0
        st.session_state.stent_deployed = False
        st.session_state.message = ""
        st.session_state.game_state = "playing"
    
    # Позиция катетера
    pos = st.slider(
        "Позиция катетера (%)",
        0, 100, int(st.session_state.catheter_position * 100)
    )
    st.session_state.catheter_position = pos / 100.0
    
    # Кнопки
    if st.button("Раздуть баллон", disabled=st.session_state.balloon_inflated or st.session_state.stent_deployed):
        st.session_state.balloon_inflated = True
        st.session_state.inflation_progress = 0.0
    
    if st.session_state.balloon_inflated and not st.session_state.stent_deployed:
        if st.button("Установить стент", disabled=st.session_state.inflation_progress < 1.0):
            # Проверка: попал ли стент на бляшку?
            t = st.session_state.catheter_position
            current_key = st.session_state.selected_artery
            success = False
            
            for art_key, plaque_t, thickness, severity in PLAQUES:
                if art_key == current_key and abs(plaque_t - t) < 0.08:
                    success = True
                    severity_text = ["лёгкой", "средней", "тяжёлой"][severity - 1]
                    occlusion = int(thickness * 100)
                    st.session_state.message = (
                        f"✅ Стентирование успешно! Бляшка {severity_text} степени "
                        f"({occlusion}% окклюзии) устранена."
                    )
                    break
            
            if not success:
                st.session_state.message = "❌ Стент установлен не на бляшке. Процедура неудачна."
            
            st.session_state.stent_deployed = True
            st.session_state.game_state = "success" if success else "failed"
    
    if st.button("🔄 Перезапустить"):
        st.session_state.catheter_position = 0.0
        st.session_state.balloon_inflated = False
        st.session_state.inflation_progress = 0.0
        st.session_state.stent_deployed = False
        st.session_state.message = ""
        st.session_state.game_state = "playing"

# ==========================
# ОТРИСОВКА
# ==========================

with col2:
    fig, ax = plt.subplots(figsize=(10, 7))
    
    # Фон
    ax.set_facecolor('#f0f0f0')
    
    # Сердце
    draw_heart(ax)
    
    # Все артерии (тонкие)
    for key, data in vasculature.items():
        pts = np.array(data["points"])
        ax.plot(pts[:, 0], pts[:, 1], color='lightgray', linewidth=2, zorder=1)
    
    # Текущая артерия (толстая)
    pts = np.array(current_artery["points"])
    ax.plot(pts[:, 0], pts[:, 1], color=current_artery["color"], linewidth=4, zorder=2, label=current_artery["name"])
    
    # Бляшки
    plaque_colors = {1: 'gold', 2: 'orange', 3: 'red'}
    for art_key, t, thickness, severity in PLAQUES:
        if art_key == st.session_state.selected_artery:
            x, y = get_plaque_position(art_key, t, vasculature)
            size = 80 + 120 * thickness
            ax.scatter(x, y, s=size, color=plaque_colors[severity], edgecolor='black', zorder=5, alpha=0.8)
    
    # Катетер
    tip_x, tip_y = interpolate_path(current_artery["points"], st.session_state.catheter_position)
    ax.scatter(tip_x, tip_y, s=120, color='red', edgecolor='black', zorder=6, marker='o')
    
    # Баллон
    if st.session_state.balloon_inflated:
        progress = min(1.0, st.session_state.inflation_progress + 0.05)  # Имитация раздутия
        st.session_state.inflation_progress = progress
        balloon_size = 80 + 100 * progress
        ax.scatter(tip_x, tip_y, s=balloon_size, facecolors='none', edgecolors='lightblue', linewidth=3, zorder=4)
    
    # Стент (установлен)
    if st.session_state.stent_deployed:
        ax.scatter(tip_x, tip_y, s=150, facecolors='none', edgecolors='green', linewidth=4, zorder=7)
    
    # Настройки графика
    ax.set_xlim(300, 900)
    ax.set_ylim(100, 700)
    ax.set_aspect('equal')
    ax.axis('off')
    ax.legend(loc='upper right')
    
    st.pyplot(fig)
    
    # Сообщение
    if st.session_state.message:
        if "успешно" in st.session_state.message:
            st.success(st.session_state.message)
        else:
            st.error(st.session_state.message)

# ==========================
# ИНФОРМАЦИЯ
# ==========================

st.markdown("---")
st.subheader("ℹ️ Информация")
st.markdown("""
- **Золотые/оранжевые/красные пятна** — атеросклеротические бляшки (лёгкая/средняя/тяжёлая степень).
- **Красная точка** — кончик катетера.
- **Голубой круг** — раздувающийся баллон.
- **Зелёный контур** — установленный стент.
- Для успеха стент должен быть установлен **непосредственно на бляшке**.
""")
