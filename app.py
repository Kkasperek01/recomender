import html
from pathlib import Path
import altair as alt
import streamlit as st
import pandas as pd
import requests
 
API_URL = "http://127.0.0.1:8000"
 
algorithms = {
    "Hybryda": "hybrid",
    "Content-based": "content",
    "Item-CF": "item_cf",
    "SVD (scikit-learn)": "svd",
    "Popularność": "popular",
}
 
categories = {
    "Wszystkie": None,
    "Telefony": "electronics.telephone",
    "Audio": "electronics.audio",
    "Laptopy": "computers.notebook",
    "Podzespoły": "computers.components",
    "Akcesoria": "computers.peripherals",
    "Biuro": "stationery",
}
 
category_names = {
    "electronics.audio.headphone": ("🎧", "Słuchawki"),
    "electronics.audio.acoustic": ("🔊", "Głośniki"),
    "electronics.audio.microphone": ("🎤", "Mikrofony"),
    "electronics.audio": ("🎵", "Audio"),
    "electronics.telephone": ("📱", "Telefony"),
    "electronics.video.tv": ("📺", "Telewizory"),
    "electronics.video.projector": ("📽️", "Projektory"),
    "electronics.video": ("🎬", "Wideo"),
    "electronics.camera": ("📷", "Aparaty i kamery"),
    "electronics.tablet": ("📲", "Tablety"),
    "electronics.clocks": ("⌚", "Zegarki"),
    "electronics": ("🔌", "Elektronika"),
    "computers.components.videocards": ("🎮", "Karty graficzne"),
    "computers.components.cpu": ("🧠", "Procesory"),
    "computers.components.motherboard": ("🧩", "Płyty główne"),
    "computers.components.memory": ("💾", "Pamięć RAM"),
    "computers.components.hdd": ("💽", "Dyski"),
    "computers.components.power_supply": ("⚡", "Zasilacze"),
    "computers.components.cooler": ("❄️", "Chłodzenie"),
    "computers.components": ("🔧", "Podzespoły"),
    "computers.peripherals.printer": ("🖨️", "Drukarki"),
    "computers.peripherals.monitor": ("🖥️", "Monitory"),
    "computers.peripherals.mouse": ("🖱️", "Myszki"),
    "computers.peripherals.keyboard": ("⌨️", "Klawiatury"),
    "computers.peripherals.camera": ("📹", "Kamery internetowe"),
    "computers.peripherals.joystick": ("🕹️", "Kontrolery do gier"),
    "computers.peripherals.wifi": ("📶", "Sprzęt Wi-Fi"),
    "computers.peripherals": ("🖱️", "Akcesoria komputerowe"),
    "computers.notebook": ("💻", "Laptopy"),
    "computers.desktop": ("🖥️", "Komputery stacjonarne"),
    "computers.ebooks": ("📖", "Czytniki e-booków"),
    "computers.network": ("📡", "Sprzęt sieciowy"),
    "computers": ("💻", "Komputery"),
    "stationery.cartrige": ("🖋️", "Tusze i tonery"),
    "stationery": ("✏️", "Artykuły biurowe"),
    "appliances.environment.vacuum": ("🧹", "Odkurzacze"),
    "appliances": ("🏠", "Sprzęt domowy"),
    "furniture": ("🪑", "Meble"),
    "auto": ("🚗", "Motoryzacja"),
    "construction.tools.drill": ("🛠️", "Wiertarki"),
    "construction.tools.light": ("💡", "Oświetlenie"),
    "construction": ("🛠️", "Narzędzia"),
}
 
chart_colors = ["#3987e5", "#d95926", "#199e70", "#c98500", "#d55181"]
 
event_names = {"view": "Obejrzane", "cart": "W koszyku", "purchase": "Kupione"}
 
 
def category_info(code):
    while code:
        if code in category_names:
            return category_names[code]
        code = code.rpartition(".")[0]
    return "📦", "Inne produkty"
 
 
def brand_name(brand):
    if brand in ("", "unknown"):
        return "Marka nieznana"
    return brand.upper() if len(brand) <= 3 else brand.title()
 
 
def format_price(price):
    return f"{price:,.2f}".replace(",", " ").replace(".", ",")
 
 
def api_get(path, params=None):
    try:
        response = requests.get(f"{API_URL}{path}", params=params)
    except requests.RequestException:
        st.error("Brak odpowiedzi z API. Uruchom je: uvicorn api:app --reload")
        st.stop()
    if response.status_code != 200:
        st.error(f"API zwróciło błąd {response.status_code} dla {path}")
        st.stop()
    return response.json()
 
 
def api_send(method, path, params=None, json=None):
    try:
        response = requests.request(method, f"{API_URL}{path}", params=params, json=json)
    except requests.RequestException:
        st.error("Brak odpowiedzi z API. Uruchom je: uvicorn api:app --reload")
        st.stop()
    if response.status_code != 200:
        st.error(f"API zwróciło błąd {response.status_code} dla {path}")
        st.stop()
 
 
def set_quantity(user_id, product_id, quantity):
    api_send("PUT", f"/cart/{user_id}/{product_id}", params={"quantity": quantity})
 
 
def send_event(user_id, product_id, event_type):
    api_send("POST", "/events", json={"user_id": user_id, "product_id": product_id, "event_type": event_type})
    if event_type == "cart":
        cart = api_get(f"/cart/{user_id}")["cart"]
        quantity = sum(item["quantity"] for item in cart if item["product_id"] == product_id)
        set_quantity(user_id, product_id, quantity + 1)
    if event_type == "purchase":
        set_quantity(user_id, product_id, 0)
    st.rerun()
 
 
def cart_panel(cart, user_id):
    if not cart:
        st.write("Koszyk jest pusty.")
        return
    for item in cart:
        product_id = item["product_id"]
        quantity = item["quantity"]
        icon, category = category_info(item["category_code"])
        st.write(f"{icon} **{brand_name(item['brand'])}**, {category}: {format_price(item['price'] * quantity)}")
        with st.container(horizontal=True, vertical_alignment="center"):
            if st.button("−", key=f"basket_less_{product_id}", disabled=quantity == 1):
                set_quantity(user_id, product_id, quantity - 1)
                st.rerun()
            st.markdown(f"{quantity} szt.", width="content")
            if st.button("+", key=f"basket_more_{product_id}"):
                set_quantity(user_id, product_id, quantity + 1)
                st.rerun()
            if st.button("Usuń", key=f"basket_remove_{product_id}"):
                set_quantity(user_id, product_id, 0)
                st.rerun()
    st.divider()
    st.write(f"**Razem: {format_price(sum(item['price'] * item['quantity'] for item in cart))}**")
    if st.button("Kup wszystko", key="basket_buy", type="primary", width="stretch"):
        api_send("POST", f"/cart/{user_id}/buy")
        st.rerun()
 
 
def product_card(product, place, user_id=None, note=None):
    product_id = product["product_id"]
    icon, category = category_info(product["category_code"])
    with st.container(key=f"card_{place}_{product_id}", gap="small"):
        st.markdown(
            f"""<div class="shop-icon">{icon}</div>
<div class="shop-brand">{html.escape(brand_name(product["brand"]))}</div>
<div class="shop-category">{category} · nr {product_id}</div>
<div class="shop-price">{format_price(product["price"])}</div>""",
            unsafe_allow_html=True,
        )
        if note is not None:
            st.markdown(f'<div class="shop-note" title="{note}">{note or "&nbsp;"}</div>', unsafe_allow_html=True)
        if user_id is None:
            return
        left, right = st.columns([2, 3])
        if left.button("Zobacz", key=f"{place}_view_{product_id}", width="stretch"):
            send_event(user_id, product_id, "view")
        if right.button("Do koszyka", key=f"{place}_cart_{product_id}", width="stretch"):
            send_event(user_id, product_id, "cart")
        if st.button("Kup", key=f"{place}_purchase_{product_id}", type="primary", width="stretch"):
            send_event(user_id, product_id, "purchase")
 
 
def product_grid(products, place, columns, user_id=None):
    for start in range(0, len(products), columns):
        for column, product in zip(st.columns(columns), products[start:start + columns]):
            with column:
                product_card(product, place, user_id)
 
 
def history_table(history):
    rows = [
        {
            "Zdarzenie": event_names[event["event_type"]],
            "Marka": brand_name(event["brand"]),
            "Kategoria": category_info(event["category_code"])[1],
            "Cena": format_price(event["price"]),
            "Nr produktu": event["product_id"],
        }
        for event in history
    ]
    st.dataframe(pd.DataFrame(rows), hide_index=True)
 
 
def product_label(product):
    icon, category = category_info(product["category_code"])
    return f"{icon} {category}, {brand_name(product['brand'])}, {format_price(product['price'])} (nr {product['product_id']})"
 
 
def choose_user(col1, col2, index=0):
    user_choice = col1.selectbox("Użytkownik", ["Nowy użytkownik"] + api_get("/users")["users"], index=index)
    if user_choice == "Nowy użytkownik":
        return col2.number_input("Numer nowego użytkownika", min_value=1, value=1001)
    col2.text_input("Numer użytkownika", str(user_choice), disabled=True)
    return user_choice
 
 
def category_chart(recs, seen):
    rows = []
    for name, products in recs.items():
        hits = sum(product["category_code"] in seen for product in products)
        rows.append({"Algorytm": name, "Trafienia": hits, "Opis": f"{hits} z {len(products)}" if products else "brak rekomendacji"})
    base = alt.Chart(pd.DataFrame(rows)).encode(
        x=alt.X("Trafienia:Q", title="Liczba produktów", scale=alt.Scale(domain=[0, 10.8]), axis=alt.Axis(values=[0, 2, 4, 6, 8, 10])),
        y=alt.Y("Algorytm:N", title=None, sort=None, axis=alt.Axis(labelLimit=200)),
        tooltip=["Algorytm", "Opis"],
    )
    bars = base.mark_bar(color=chart_colors[0], height=22, cornerRadiusEnd=4)
    labels = base.mark_text(align="left", dx=6, color="#eef0f7", fontSize=14).encode(text="Opis:N")
    with st.container(key="panel_seen"):
        st.subheader("Ile z 10 rekomendacji jest z kategorii, które ta osoba już zna?")
        st.altair_chart((bars + labels).properties(height=260))
        st.caption(
            "Wykres opisuje jedną osobę i jej 20 ostatnich zdarzeń. Nie mierzy trafności: content-based z założenia "
            "poleca podobne produkty, więc zwykle wypada tu wysoko. Jakość algorytmów pokazują „Wyniki eksperymentów”."
        )
 
 
def compare_for_user(user_id):
    history = api_get(f"/history/{user_id}")["history"]
    recs = {}
    for name, key in algorithms.items():
        recs[name] = api_get(f"/recommendations/{user_id}", {"algorithm": key, "k": 10})["recommendations"]
 
    seen = {event["category_code"] for event in history} - {"", "unknown"}
    seen_names = sorted({category_info(code)[1] for code in seen})
    if seen:
        st.markdown(f"**Ten użytkownik miał kontakt z kategoriami:** {', '.join(seen_names)}")
    else:
        st.info("Brak znanych kategorii w historii tego użytkownika, dlatego wykres się nie pojawi.")
 
    if seen:
        category_chart(recs, seen)
 
    with st.container(key="recommended"):
        st.subheader("Pierwsze 5 rekomendacji z każdego algorytmu")
        st.caption("🔁 oznacza produkt, który w swojej piątce ma też inny algorytm.")
        shown = {name: [product["product_id"] for product in products[:5]] for name, products in recs.items()}
        for column, (name, products) in zip(st.columns(len(recs)), recs.items()):
            with column:
                st.markdown(f"**{name}**")
                if not products:
                    st.info("Brak rekomendacji. Ten algorytm nie zna jeszcze tej osoby (zimny start).")
                for product in products[:5]:
                    others = [other for other in shown if other != name and product["product_id"] in shown[other]]
                    note = f"🔁 {', '.join(others)}" if others else ""
                    product_card(product, f"compare_{algorithms[name]}", note=note)
 
 
@st.cache_resource
def load_results():
    comparison = pd.read_csv("results/porownanie.csv", index_col=0)
    alpha = pd.read_csv("results/alpha.csv", index_col=0)
    groups = pd.read_csv("results/grupy.csv", index_col=0)
    return comparison, alpha, groups
 
 
st.set_page_config(page_title="System rekomendacji", layout="wide")
st.html(Path("style.css"))
 
with st.container(key="menu"):
    view = st.radio(
        "Widok",
        ["Sklep", "Polecane dla ciebie", "Podobne produkty", "Porównanie algorytmów"],
        horizontal=True,
        label_visibility="collapsed",
    )
 
if view != "Sklep":
    st.title("System rekomendacji produktów")
 
if view == "Sklep":
    with st.container(key="topbar"):
        logo, client, basket = st.columns([5, 2, 2], vertical_alignment="center")
        logo.markdown('<div class="shop-logo">Sklep z elektroniką</div>', unsafe_allow_html=True)
        user_id = client.number_input("Numer klienta", min_value=1, value=2001)
        history = api_get(f"/history/{user_id}")["history"]
        cart = api_get(f"/cart/{user_id}")["cart"]
        count = sum(item["quantity"] for item in cart)
        with basket.popover(f"Koszyk ({count})", width="stretch"):
            cart_panel(cart, user_id)
 
    category_name = st.segmented_control(
        "Kategorie", list(categories.keys()), default="Wszystkie", key="shop_category", label_visibility="collapsed"
    ) or "Wszystkie"
 
    shop = api_get("/products", {"category": categories[category_name], "limit": 12})["products"]
    recs = api_get(f"/recommendations/{user_id}", {"algorithm": "hybrid", "k": 5})["recommendations"]
 
    with st.container(key="recommended"):
        st.subheader("Polecane dla Ciebie")
        if not history:
            st.caption("Nie masz jeszcze zdarzeń, dlatego widzisz najpopularniejsze produkty.")
        product_grid(recs, "recs", 5, user_id)
 
    st.subheader("Produkty" if category_name == "Wszystkie" else category_name)
    if not shop:
        st.info("Brak produktów w tej kategorii.")
    product_grid(shop, "shop", 4, user_id)
 
    st.subheader("Twoje ostatnie zdarzenia")
    if history:
        history_table(history[:5])
    else:
        st.info("Brak zdarzeń. Kliknij Zobacz, Do koszyka albo Kup przy dowolnym produkcie.")
 
elif view == "Polecane dla ciebie":
    st.header("Rekomendacje dla wybranego użytkownika")
 
    with st.container(key="panel_filters"):
        col1, col2, col3 = st.columns(3)
        user_id = choose_user(col1, col2)
        algo_name = col3.selectbox("Algorytm", list(algorithms.keys()))
        col1, col2, col3, col4 = st.columns(4)
        category_name = col1.selectbox("Kategoria", list(categories.keys()))
        min_price = col2.number_input("Cena od", min_value=0.0, value=None)
        max_price = col3.number_input("Cena do", min_value=0.0, value=None)
        k = col4.slider("Liczba rekomendacji", 1, 20, 10)
 
    params = {
        "algorithm": algorithms[algo_name],
        "k": k,
        "category": categories[category_name],
        "min_price": min_price,
        "max_price": max_price,
    }
    recs = api_get(f"/recommendations/{user_id}", params)["recommendations"]
    history = api_get(f"/history/{user_id}")["history"]
 
    with st.container(key="recommended"):
        st.subheader(f" Rekomendacje: {algo_name}")
        if recs:
            st.caption("Przyciski na kartach symulują zdarzenia tego użytkownika.")
            product_grid(recs, "user", 5, user_id)
        else:
            st.warning("Brak produktów dla tych ustawień.")
 
    st.subheader("Historia (20 ostatnich zdarzeń)")
    if history:
        history_table(history)
    else:
        st.info("Ten użytkownik nie ma jeszcze żadnych zdarzeń.")
 
elif view == "Podobne produkty":
    st.header("Podobne produkty")
    products = api_get("/products", {"limit": 50})["products"]
 
    with st.container(key="panel_filters"):
        col1, col2 = st.columns([3, 1])
        product_choice = col1.selectbox("Produkt", products, format_func=product_label)
        k = col2.slider("Liczba rekomendacji", 1, 20, 10)
 
    product_id = product_choice["product_id"]
    cf = api_get(f"/similar/{product_id}", {"algorithm": "item_cf", "k": k})["similar"]
    cb = api_get(f"/similar/{product_id}", {"algorithm": "content", "k": k})["similar"]
 
    with st.container(key="recommended"):
        st.subheader("Item-CF: inni klienci oglądali też")
        product_grid(cf, "cf", 5)
 
    with st.container(key="panel_content"):
        st.subheader("Content-based: podobne cechy")
        product_grid(cb, "cb", 5)
 
else:
    st.header("Porównanie algorytmów")
    part = st.segmented_control(
        "Część", ["Dla użytkownika", "Wyniki eksperymentów"], default="Dla użytkownika", key="compare_part",
        label_visibility="collapsed",
    ) or "Dla użytkownika"
 
    if part == "Dla użytkownika":
        with st.container(key="panel_filters"):
            col1, col2 = st.columns(2)
            user_id = choose_user(col1, col2, index=1)
        compare_for_user(user_id)
        st.stop()
 
    comparison, alpha, groups = load_results()
 
    with st.container(key="panel_table"):
        st.subheader("Porównanie 5 algorytmów (K = 10)")
        st.dataframe(comparison[["precision", "recall", "hit_rate", "coverage", "time"]])
 
    col1, col2 = st.columns(2)
    with col1, st.container(key="panel_quality"):
        st.subheader("Precision i Recall")
        st.bar_chart(comparison[["precision", "recall"]], stack=False, sort=False, color=chart_colors[:2])
    with col2, st.container(key="panel_alpha"):
        st.subheader("Wpływ α na hybrydę")
        st.line_chart(alpha[["precision", "hit_rate"]], color=[chart_colors[0], chart_colors[2]])
 
    with st.container(key="panel_groups"):
        st.subheader("HitRate@10 w grupach aktywności")
        st.bar_chart(groups.loc[["1-2", "3-9", "10+"]], stack=False, sort=False, color=chart_colors)
 
    with st.container(key="recommended"):
        st.subheader("Wnioski")
        st.markdown("Popularność osiągnęła najwyższą trafność rekomendacji, natomiast hybryda stanowi dobry kompromis pomiędzy trafnością a różnorodnością.")
        st.markdown("SVD wyraźnie poprawia wyniki wraz ze wzrostem liczby interakcji użytkownika, podczas gdy Item-CF traci skuteczność.")
        st.markdown("Najlepszą wartością parametru α dla hybrydy okazało się 0,25.")
 