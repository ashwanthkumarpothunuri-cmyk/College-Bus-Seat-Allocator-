"""College Bus Seat Allocator - Streamlit web interface.

Run:  streamlit run app.py
"""
import html

import streamlit as st

import allocator as al

st.set_page_config(page_title="College Bus Seat Allocator", page_icon="🚌", layout="centered")

st.title("🚌 College Bus Seat Allocator")
st.caption("Book a seat on your bus route. Full bus? You join the waitlist.")

data = al.load()

# message left by the previous action (shown after the page reruns)
if "flash" in st.session_state:
    kind, msg = st.session_state.pop("flash")
    getattr(st, kind)(msg)

route = st.sidebar.selectbox("Choose route", list(al.ROUTES))
info = data[route]
total = al.ROUTES[route]

c1, c2, c3 = st.columns(3)
c1.metric("Filled", f"{len(info['seats'])}/{total}")
c2.metric("Free", total - len(info["seats"]))
c3.metric("Waitlist", len(info["waitlist"]))

tab_map, tab_book, tab_cancel = st.tabs(["Seat map", "Book a seat", "Cancel booking"])

with tab_map:
    cells = []
    for n in range(1, total + 1):
        who = info["seats"].get(str(n))
        bg, fg = ("#F5B301", "#1F2937") if who else ("#E5E7EB", "#6B7280")
        label = html.escape(who) if who else "free"
        cells.append(
            f'<div style="background:{bg};color:{fg};border-radius:8px;padding:10px 4px;'
            f'text-align:center;font-size:14px"><b>{n}</b><br>{label}</div>'
        )
    st.markdown(
        '<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:8px">'
        + "".join(cells) + "</div>",
        unsafe_allow_html=True,
    )
    st.write("")
    if info["waitlist"]:
        st.write("**Waitlist:** " + ", ".join(f"{i}. {s}" for i, s in enumerate(info["waitlist"], 1)))
    else:
        st.write("**Waitlist:** empty")

with tab_book:
    with st.form("book_form", clear_on_submit=True):
        student = st.text_input("Student name / ID")
        options = ["Any free seat"] + al.free_seats(data, route)
        seat_choice = st.selectbox("Preferred seat", options)
        if st.form_submit_button("Book seat", type="primary"):
            wanted = None if seat_choice == "Any free seat" else seat_choice
            st.session_state["flash"] = al.book(data, route, student, wanted)
            st.rerun()

with tab_cancel:
    with st.form("cancel_form", clear_on_submit=True):
        student = st.text_input("Student name / ID")
        if st.form_submit_button("Cancel booking"):
            st.session_state["flash"] = al.cancel(data, route, student)
            st.rerun()
