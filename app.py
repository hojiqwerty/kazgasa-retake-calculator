import streamlit as st

# Настройка страницы
st.set_page_config(
    page_title="Калькулятор пропусков и риска пересдачи (КазГАСА)",
    page_icon="🎓",
    layout="centered",
)


def fmt_num(value: float) -> str:
    """Форматирует число без лишних нулей после запятой (например, 15.0 -> 15, 11.25 -> 11.25)."""
    return f"{value:.2f}".rstrip("0").rstrip(".")


def fmt_money(value: int | float) -> str:
    """Форматирует сумму в тенге с пробелами между разрядами."""
    return f"{int(round(value)):,}".replace(",", " ") + " ₸"


# Верхний блок заголовка по эскизу
with st.container(border=True):
    st.markdown(
        "<h2 style='text-align: center; margin-bottom: 4px;'>Калькулятор пропусков и риска пересдачи</h2>"
        "<p style='text-align: center; color: gray; margin-top: 0;'>КазГАСА — проверка допуска к сессии</p>",
        unsafe_allow_html=True,
    )

# Основная форма ввода
with st.form("kazgasa_attendance_form"):
    # Строка 1: Название дисциплины
    c1, c2 = st.columns([1.2, 1.8], vertical_alignment="center")
    c1.markdown("**Название дисциплины**")
    subject_name = c2.text_input(
        "Название дисциплины",
        placeholder="Например: Строительная механика",
        label_visibility="collapsed",
    )

    # Строка 2: Кол-во кредитов
    c1, c2 = st.columns([1.2, 1.8], vertical_alignment="center")
    c1.markdown("**Кол-во кредитов**")
    credits = c2.number_input(
        "Кол-во кредитов",
        min_value=0,
        max_value=20,
        value=4,
        step=1,
        label_visibility="collapsed",
    )

    # Строка 3: Пропущено часов нб
    c1, c2 = st.columns([1.2, 1.8], vertical_alignment="center")
    c1.markdown("**Пропущено часов нб**")
    missed_hours = c2.number_input(
        "Пропущено часов нб",
        min_value=0,
        max_value=500,
        value=6,
        step=1,
        label_visibility="collapsed",
    )

    # Строка 4: Цена 1 кредита
    c1, c2 = st.columns([1.2, 1.8], vertical_alignment="center")
    c1.markdown("**Цена 1 кредита (₸)**")
    credit_cost = c2.number_input(
        "Цена 1 кредита",
        min_value=0,
        value=25000,
        step=1000,
        label_visibility="collapsed",
    )

    st.write("")
    submitted = st.form_submit_button(
        "Рассчитать статус допуска",
        type="primary",
        use_container_width=True,
    )

# Блок «Результат проверки»
if submitted:
    with st.container(border=True):
        st.markdown(
            "<h4 style='text-align: center; margin-top: 0;'>Результат проверки</h4>",
            unsafe_allow_html=True,
        )
        st.divider()

        # Проверка корректности ввода (правило №5 из тетради)
        if credits <= 0 or missed_hours < 0 or credit_cost < 0:
            st.error("Ошибка ввода: количество кредитов должно быть больше 0, а часы и цена не могут быть отрицательными.")
        else:
            total_hours = credits * 15

            if missed_hours > total_hours:
                st.error(
                    f"Ошибка ввода: пропущено часов ({missed_hours} ч.) больше, чем общее количество часов по предмету ({total_hours} ч.)."
                )
            else:
                # 1–5. Расчёт показателей по заданным формулам
                limit_hours = total_hours * 0.25
                absence_percent = (missed_hours / total_hours) * 100
                diff_hours = limit_hours - missed_hours
                retake_cost = credits * credit_cost

                display_subject = subject_name.strip() if subject_name.strip() else "Не указана"
                st.caption(f"Дисциплина: **{display_subject}**")

                # Строка про остаток безопасных часов или превышение
                if diff_hours >= 0:
                    safe_hours_text = f"**{fmt_num(diff_hours)} ч.** (до порога 25%)"
                else:
                    over_hours = abs(diff_hours)
                    safe_hours_text = f"**0 ч.** *(превышение лимита на {fmt_num(over_hours)} ч.)*"

                # Вывод всех пунктов по эскизу
                st.markdown(
                    f"* **Всего часов за семестр (15 нед.):** {total_hours} ч.\n"
                    f"* **Допустимый лимит нб (25%):** {fmt_num(limit_hours)} ч.\n"
                    f"* **Текущий процент:** {fmt_num(absence_percent)}%\n"
                    f"* **Осталось безопасных часов:** {safe_hours_text}\n"
                    f"* **Финансовый риск (Retake):** {fmt_money(retake_cost)}"
                )

                st.write("")

                # 6. Цветовой статус допуска
                if absence_percent <= 20:
                    st.success("✅ **Статус: Безопасная зона** — допуск к сессии в норме.")
                elif absence_percent <= 25:
                    st.warning("⚠️ **Статус: Пограничная зона** — вы близки к пределу пропусков, пропускать больше нельзя.")
                else:
                    st.error(
                        f"🚨 **Статус: Риск недопуска** — превышен лимит 25%. "
                        f"Возможный Retake / летний семестр: **{fmt_money(retake_cost)}**."
                    )
