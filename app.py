import streamlit as st

st.set_page_config(
    page_title="Калькулятор пропусков | КазГАСА",
    page_icon="🏛️",
    layout="centered",
)

# Инициализация хранилища дисциплин семестра и счётчика порядковых номеров
if "semester_subjects" not in st.session_state:
    st.session_state.semester_subjects = []
if "subject_counter" not in st.session_state:
    st.session_state.subject_counter = 1

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2.5rem;
        max-width: 780px;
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


def calc_subject_stats(credits, missed_hours, credit_cost):
    total_hours = credits * 15
    limit_hours = total_hours * 0.25
    absence_percent = (missed_hours / total_hours) * 100
    diff_hours = limit_hours - missed_hours
    retake_cost = credits * credit_cost

    if absence_percent <= 20:
        status_label = "🟢 Безопасная зона"
        zone = "green"
    elif absence_percent <= 25:
        status_label = "🟡 Пограничная зона"
        zone = "yellow"
    else:
        status_label = "🔴 Риск недопуска"
        zone = "red"

    return {
        "total_hours": total_hours,
        "limit_hours": limit_hours,
        "absence_percent": absence_percent,
        "diff_hours": diff_hours,
        "retake_cost": retake_cost,
        "status_label": status_label,
        "zone": zone,
    }


def sort_semester_subjects():
    """Сортирует дисциплины семестра по убыванию процента пропусков."""
    st.session_state.semester_subjects.sort(
        key=lambda item: (item["missed_hours"] / (item["credits"] * 15)) * 100,
        reverse=True,
    )


st.markdown(
    """
    <div class="hero-card">
        <div class="hero-badge">🏛️ КазГАСА • Контроль посещаемости</div>
        <h1 class="hero-title">Калькулятор пропусков и риска пересдачи</h1>
        <p class="hero-subtitle">
            Расчёт остатка безопасных часов «нб», статуса допуска к сессии и сводная таблица дисциплин семестра
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Форма проверки новой дисциплины
with st.form("kazgasa_attendance_form"):
    st.markdown("##### 📋 Проверка дисциплины")

    subject_name = st.text_input(
        "Название дисциплины",
        placeholder="Оставьте пустым для автоимени (Дисциплина #1) или введите название...",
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
    btn_col1, btn_col2 = st.columns([1.4, 1.6])
    with btn_col1:
        submitted = st.form_submit_button(
            "🔍 Рассчитать статус",
            use_container_width=True,
        )
    with btn_col2:
        save_submitted = st.form_submit_button(
            "➕ Рассчитать и добавить в семестр",
            type="primary",
            use_container_width=True,
        )

# Обработка нажатия любой из кнопок формы
if submitted or save_submitted:
    if credits <= 0 or missed_hours < 0 or credit_cost < 0:
        st.error("Ошибка ввода: количество кредитов должно быть больше 0, а часы и цена не могут быть отрицательными.")
    else:
        total_hours = credits * 15

        if missed_hours > total_hours:
            st.error(
                f"Ошибка ввода: пропущено часов ({missed_hours} ч.) больше, чем общее количество часов по предмету ({total_hours} ч.)."
            )
        else:
            raw_name = subject_name.strip()
            if raw_name:
                display_subject = raw_name
            else:
                display_subject = f"Дисциплина #{st.session_state.subject_counter}"

            # Сохранение или обновление дисциплины в таблице семестра
            if save_submitted:
                if not raw_name:
                    st.session_state.semester_subjects.append(
                        {
                            "name": display_subject,
                            "credits": int(credits),
                            "missed_hours": int(missed_hours),
                            "credit_cost": int(credit_cost),
                        }
                    )
                    st.session_state.subject_counter += 1
                else:
                    updated_existing = False
                    for item in st.session_state.semester_subjects:
                        if item["name"].lower() == display_subject.lower():
                            item["credits"] = int(credits)
                            item["missed_hours"] = int(missed_hours)
                            item["credit_cost"] = int(credit_cost)
                            updated_existing = True
                            break

                    if not updated_existing:
                        st.session_state.semester_subjects.append(
                            {
                                "name": display_subject,
                                "credits": int(credits),
                                "missed_hours": int(missed_hours),
                                "credit_cost": int(credit_cost),
                            }
                        )
                        st.session_state.subject_counter += 1

                sort_semester_subjects()
                st.toast(f"Дисциплина «{display_subject}» сохранена и отсортирована по риску!", icon="✅")

            stats = calc_subject_stats(credits, missed_hours, credit_cost)

            with st.container(border=True):
                st.markdown(f"#### 📊 Результат проверки: `{display_subject}`")

                if stats["zone"] == "green":
                    st.success("✅ **Статус: Безопасная зона** — допуск к экзаменационной сессии в норме.")
                elif stats["zone"] == "yellow":
                    st.warning("⚠️ **Статус: Пограничная зона** — вы у самой границы лимита (20–25%), пропускать больше нельзя.")
                else:
                    st.error(
                        f"🚨 **Статус: Риск недопуска** — превышен лимит 25%. "
                        f"Возможный Retake / летний семестр: **{fmt_money(stats['retake_cost'])}**."
                    )

                limit_usage_ratio = min(missed_hours / stats["limit_hours"], 1.0) if stats["limit_hours"] > 0 else 1.0
                st.caption(
                    f"Использовано **{fmt_num(missed_hours)} ч.** из **{fmt_num(stats['limit_hours'])} ч.** допустимого лимита "
                    f"(**{fmt_num(stats['absence_percent'])}%** от всех {stats['total_hours']} ч. семестра)"
                )
                st.progress(limit_usage_ratio)

                st.write("")

                m1, m2 = st.columns(2)
                m1.metric(
                    label="Всего часов за семестр (15 нед.)",
                    value=f"{stats['total_hours']} ч.",
                    help=f"{credits} кр. × 15 нед.",
                )
                m2.metric(
                    label="Допустимый лимит пропусков (25%)",
                    value=f"{fmt_num(stats['limit_hours'])} ч.",
                    help="Максимум часов «нб» до недопуска",
                )

                m3, m4 = st.columns(2)
                if stats["diff_hours"] >= 0:
                    m3.metric(
                        label="Осталось безопасных часов",
                        value=f"{fmt_num(stats['diff_hours'])} ч.",
                        delta=f"Текущий процент: {fmt_num(stats['absence_percent'])}%",
                        delta_color="normal",
                    )
                else:
                    over_hours = abs(stats["diff_hours"])
                    m3.metric(
                        label="Осталось безопасных часов",
                        value="0 ч.",
                        delta=f"Превышение на {fmt_num(over_hours)} ч.",
                        delta_color="inverse",
                    )

                m4.metric(
                    label="Финансовый риск (Retake)",
                    value=fmt_money(stats["retake_cost"]),
                    delta=f"{credits} кр. × {fmt_money(credit_cost)}",
                    delta_color="off",
                )

# Сводная интерактивная таблица семестра
st.write("")
with st.container(border=True):
    st.markdown("#### 🗂️ Дисциплины семестра (трекер пропусков)")
    st.caption("Отсортировано по убыванию процента пропусков — наиболее критичные предметы сверху")

    if st.session_state.semester_subjects:
        sort_semester_subjects()

        # Шапка таблицы
        h1, h2, h3, h4, h5 = st.columns([2.1, 1.3, 1.6, 1.3, 1.3])
        h1.caption("**Дисциплина**")
        h2.caption("**Пропуски**")
        h3.caption("**Статус**")
        h4.caption("**Риск Retake**")
        h5.caption("**Действия**")
        st.divider()

        total_retake_risk = 0
        at_risk_retake_sum = 0
        at_risk_count = 0

        for idx, subj in enumerate(st.session_state.semester_subjects):
            s = calc_subject_stats(subj["credits"], subj["missed_hours"], subj["credit_cost"])
            total_retake_risk += s["retake_cost"]
            if s["zone"] == "red":
                at_risk_retake_sum += s["retake_cost"]
                at_risk_count += 1

            c1, c2, c3, c4, c5 = st.columns([2.1, 1.3, 1.6, 1.3, 1.3], vertical_alignment="center")

            c1.markdown(f"**{subj['name']}**  \n`{subj['credits']} кр. • лимит {fmt_num(s['limit_hours'])} ч.`")
            c2.markdown(f"**{subj['missed_hours']} / {s['total_hours']} ч.**  \n({fmt_num(s['absence_percent'])}%)")
            c3.markdown(f"**{s['status_label']}**")
            c4.markdown(f"**{fmt_money(s['retake_cost'])}**")

            # Кнопка +1 ч. (1 пара) и кнопка 🗑️ для удаления конкретной строки
            b_plus, b_del = c5.columns([1.3, 1])
            can_add = subj["missed_hours"] < s["total_hours"]
            if b_plus.button(
                "+1 ч.",
                key=f"plus_{idx}",
                disabled=not can_add,
                help="Добавить 1 пропущенный час (1 пару) и пересчитать статус",
                use_container_width=True,
            ):
                st.session_state.semester_subjects[idx]["missed_hours"] += 1
                sort_semester_subjects()
                st.rerun()

            if b_del.button(
                "🗑️",
                key=f"del_{idx}",
                help=f"Удалить «{subj['name']}» из списка",
                use_container_width=True,
            ):
                st.session_state.semester_subjects.pop(idx)
                st.rerun()

            st.divider()

        # Итоговые показатели по всему семестру
        sum_col1, sum_col2 = st.columns(2)
        sum_col1.metric(
            label="Общая стоимость Retake по всем предметам",
            value=fmt_money(total_retake_risk),
            help="Суммарная стоимость повторного изучения всех добавленных дисциплин",
        )
        sum_col2.metric(
            label="Сумма к оплате по предметам с недопуском (>25%)",
            value=fmt_money(at_risk_retake_sum),
            delta=f"Предметов в красной зоне: {at_risk_count}" if at_risk_count > 0 else "Все предметы в допуске",
            delta_color="inverse" if at_risk_count > 0 else "normal",
        )

        st.write("")
        # Кнопка «Очистить все предметы» внизу списка
        if st.button("🗑️ Очистить все предметы", use_container_width=True):
            st.session_state.semester_subjects = []
            st.session_state.subject_counter = 1
            st.rerun()
    else:
        st.info(
            "Список семестра пока пуст. Введите параметры дисциплины выше и нажмите **«➕ Рассчитать и добавить в семестр»**, "
            "чтобы отслеживать все предметы и нажимать **«+1 ч.»** при новых пропусках."
        )

st.markdown(
    '<div class="footer-note">КазГАСА • Учебный инструмент расчёта академических пропусков (1 кредит = 15 ч., порог = 25%)</div>',
    unsafe_allow_html=True,
)
