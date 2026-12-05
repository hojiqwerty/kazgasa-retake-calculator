import streamlit as st

st.set_page_config(
    page_title="Калькулятор пропусков | КазГАСА",
    page_icon="🏛️",
    layout="centered",
)

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2.5rem;
        max-width: 720px;
    }
    .hero-card {
        background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 65%, #0284c7 100%);
        padding: 1.75rem 1.5rem;
        border-radius: 16px;
        color: #ffffff;
        margin-bottom: 1.25rem;
        box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.25);
    }
    .hero-badge {
        display: inline-block;
        background: rgba(255, 255, 255, 0.16);
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        margin-bottom: 0.65rem;
    }
    .hero-title {
        font-size: 1.65rem;
        font-weight: 700;
        line-height: 1.25;
        margin: 0 0 0.4rem 0;
        color: #ffffff;
    }
    .hero-subtitle {
        font-size: 0.95rem;
        color: #e0f2fe;
        margin: 0;
        line-height: 1.45;
    }
    div[data-testid="stMetric"] {
        background-color: rgba(148, 163, 184, 0.12);
        border: 1px solid rgba(148, 163, 184, 0.25);
        padding: 12px 14px;
        border-radius: 12px;
    }
    div[data-testid="stMetricLabel"] {
        font-size: 0.82rem;
        opacity: 0.85;
    }
    div[data-testid="stMetricValue"] {
        font-size: 1.35rem;
        font-weight: 700;
    }
    div.stFormSubmitButton > button {
        border-radius: 10px;
        font-weight: 600;
        padding: 0.6rem 1rem;
        font-size: 1rem;
    }
    .footer-note {
        text-align: center;
        color: #94a3b8;
        font-size: 0.8rem;
        margin-top: 1.5rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def fmt_num(value):
    return f"{value:.2f}".rstrip("0").rstrip(".")


def fmt_money(value):
    return f"{int(round(value)):,}".replace(",", " ") + " ₸"


st.markdown(
    """
    <div class="hero-card">
        <div class="hero-badge">🏛️ КазГАСА • Контроль посещаемости</div>
        <h1 class="hero-title">Калькулятор пропусков и риска пересдачи</h1>
        <p class="hero-subtitle">
            Мгновенный расчёт остатка безопасных часов «нб», статуса допуска к сессии и стоимости возможного Retake
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.form("kazgasa_attendance_form"):
    st.markdown("##### 📋 Параметры дисциплины")

    subject_name = st.text_input(
        "Название дисциплины",
        placeholder="Например: Строительная механика, Инженерная графика, Архитектура...",
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        credits = st.number_input(
            "📚 Кол-во кредитов",
            min_value=0,
            max_value=20,
            value=4,
            step=1,
            help="Обычно от 2 до 5 кредитов за дисциплину (1 кредит = 15 академических часов)",
        )

    with col2:
        missed_hours = st.number_input(
            "⏱️ Пропущено часов «нб»",
            min_value=0,
            max_value=500,
            value=6,
            step=1,
            help="Количество пропущенных академических часов без уважительной причины",
        )

    with col3:
        credit_cost = st.number_input(
            "💳 Цена 1 кредита (₸)",
            min_value=0,
            value=25000,
            step=1000,
            help="Стоимость одного кредита при повторном изучении (Retake)",
        )

    st.write("")
    submitted = st.form_submit_button(
        "🔍 Рассчитать статус допуска",
        type="primary",
        use_container_width=True,
    )

if submitted:
    if credits <= 0 or missed_hours < 0 or credit_cost < 0:
        st.error("Ошибка ввода: количество кредитов должно быть больше 0, а часы и цена не могут быть отрицательными.")
    else:
        total_hours = credits * 15

        if missed_hours > total_hours:
            st.error(
                f"Ошибка ввода: пропущено часов ({missed_hours} ч.) больше, чем общее количество часов по предмету ({total_hours} ч.)."
            )
        else:
            limit_hours = total_hours * 0.25
            absence_percent = (missed_hours / total_hours) * 100
            diff_hours = limit_hours - missed_hours
            retake_cost = credits * credit_cost

            display_subject = subject_name.strip() if subject_name.strip() else "Дисциплина не указана"

            with st.container(border=True):
                st.markdown(f"#### 📊 Результат проверки: `{display_subject}`")

                if absence_percent <= 20:
                    st.success("✅ **Статус: Безопасная зона** — допуск к экзаменационной сессии в норме.")
                elif absence_percent <= 25:
                    st.warning("⚠️ **Статус: Пограничная зона** — вы у самой границы лимита (20–25%), пропускать больше нельзя.")
                else:
                    st.error(
                        f"🚨 **Статус: Риск недопуска** — превышен лимит 25%. "
                        f"Возможный Retake / летний семестр: **{fmt_money(retake_cost)}**."
                    )

                limit_usage_ratio = min(missed_hours / limit_hours, 1.0) if limit_hours > 0 else 1.0
                st.caption(
                    f"Использовано **{fmt_num(missed_hours)} ч.** из **{fmt_num(limit_hours)} ч.** допустимого лимита "
                    f"(**{fmt_num(absence_percent)}%** от всех {total_hours} ч. семестра)"
                )
                st.progress(limit_usage_ratio)

                st.write("")

                m1, m2 = st.columns(2)
                m1.metric(
                    label="Всего часов за семестр (15 нед.)",
                    value=f"{total_hours} ч.",
                    help=f"{credits} кр. × 15 нед.",
                )
                m2.metric(
                    label="Допустимый лимит пропусков (25%)",
                    value=f"{fmt_num(limit_hours)} ч.",
                    help="Максимум часов «нб» до недопуска",
                )

                m3, m4 = st.columns(2)
                if diff_hours >= 0:
                    m3.metric(
                        label="Осталось безопасных часов",
                        value=f"{fmt_num(diff_hours)} ч.",
                        delta=f"Текущий процент: {fmt_num(absence_percent)}%",
                        delta_color="normal",
                    )
                else:
                    over_hours = abs(diff_hours)
                    m3.metric(
                        label="Осталось безопасных часов",
                        value="0 ч.",
                        delta=f"Превышение на {fmt_num(over_hours)} ч.",
                        delta_color="inverse",
                    )

                m4.metric(
                    label="Финансовый риск (Retake)",
                    value=fmt_money(retake_cost),
                    delta=f"{credits} кр. × {fmt_money(credit_cost)}",
                    delta_color="off",
                )

st.markdown(
    '<div class="footer-note">КазГАСА • Учебный инструмент расчёта академических пропусков (1 кредит = 15 ч., порог = 25%)</div>',
    unsafe_allow_html=True,
)
