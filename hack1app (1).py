import sys
import os
from PyQt5.QtWidgets import *
from PyQt5.QtCore import QUrl, Qt
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtGui import QPixmap
from geopy.geocoders import Nominatim
import folium

# -------- إعدادات عامة --------
MATERIAL_PRICES = {  # السعر لكل كيلو حسب النوع
    "Plastic": 8.5,
    "Paper": 5,
    "Cans": 12,
    "Glass": 6
}
ADMIN_PASSWORD = "1234"
DELIVERY_FEE = 20
orders = []

# -------------------------
# شاشة البداية: اختيار User أو Admin
# -------------------------
class RoleScreen(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("♻ Recycling App")
        self.resize(400,280)
        self.setStyleSheet("""
            QWidget {background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #1e3c72, stop:1 #2a5298);}
            QPushButton {background-color:#2ecc71;color:white;font-size:18px;border-radius:12px;padding:8px;}
            QPushButton:hover { background:#27ae60; }
            QLabel { color:white;font-size:22px; }
        """)
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(20,20,20,20)
        title = QLabel("♻ Recycling System")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        user_btn = QPushButton("User")
        user_btn.clicked.connect(self.open_user)
        admin_btn = QPushButton("Admin")
        admin_btn.clicked.connect(self.open_admin)
        layout.addWidget(user_btn)
        layout.addWidget(admin_btn)
        self.setLayout(layout)

    def open_user(self):
        self.user = UserScreen()
        self.user.show()
        self.close()

    def open_admin(self):
        self.admin_login = AdminLogin()
        self.admin_login.show()
        self.close()

# -------------------------
# شاشة User لإدخال البيانات
# -------------------------
class UserScreen(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("User Order")
        self.resize(750,650)
        self.setStyleSheet("""
            QWidget { background-color:#1c2b2b; color:white; }  /* خلفية غامقة */
            QLabel { font-size:14px; color:white; }
            QLineEdit, QSpinBox, QComboBox {
                padding:5px;
                border:1px solid #555;
                border-radius:6px;
                background-color:#2c3e3e;   /* لون خلفية غامق */
                color:white;                 /* لون الخط أبيض */
            }
            QPushButton { 
                background-color:#27ae60;
                color:white;
                border-radius:8px;
                padding:5px;
            }
            QPushButton:hover { background:#1e8449; }
        """)

        layout = QVBoxLayout()
        layout.setSpacing(5)
        layout.setContentsMargins(10,10,10,10)

        # اسم العميل
        self.name = QLineEdit()
        self.name.setPlaceholderText("Enter your name")
        layout.addWidget(QLabel("Customer Name:"))
        layout.addWidget(self.name)

        # العنوان
        self.address = QLineEdit()
        self.address.setPlaceholderText("Enter address...")
        self.address.textChanged.connect(self.update_map)
        layout.addWidget(QLabel("Address:"))
        layout.addWidget(self.address)

        # نوع النفايات
        self.type_box = QComboBox()
        self.type_box.addItems(["Plastic","Paper","Cans","Glass"])
        layout.addWidget(QLabel("Waste Type:"))
        layout.addWidget(self.type_box)

        # الوزن
        self.weight = QSpinBox()
        self.weight.setRange(1,1000)
        self.weight.setValue(5)
        self.weight.valueChanged.connect(self.calculate_price)
        layout.addWidget(QLabel("Weight (kg):"))
        layout.addWidget(self.weight)

        # السعر لكل قطعة والسعر الإجمالي
        self.price_label = QLabel("Price per kg: 0 EGP")
        self.total_label = QLabel("Total Price: 0 EGP")
        layout.addWidget(self.price_label)
        layout.addWidget(self.total_label)

        # رفع صورة
        self.image_path = ""
        upload_btn = QPushButton("Upload Image")
        upload_btn.clicked.connect(self.upload_image)
        layout.addWidget(upload_btn)

        # ارسال الطلب
        submit_btn = QPushButton("Submit Order")
        submit_btn.clicked.connect(self.submit_order)
        layout.addWidget(submit_btn)

        # زر رجوع
        back_btn = QPushButton("Back")
        back_btn.clicked.connect(self.go_back)
        layout.addWidget(back_btn)

        # خريطة
        self.map_view = QWebEngineView()
        layout.addWidget(self.map_view)

        self.setLayout(layout)
        self.calculate_price()

    def calculate_price(self):
        mat = self.type_box.currentText()
        price_per_kg = MATERIAL_PRICES.get(mat, 0)
        self.price_label.setText(f"Price per kg: {price_per_kg} EGP")
        total = self.weight.value() * price_per_kg
        self.total_label.setText(f"Total Price: {total:.2f} EGP")

    def update_map(self):
        addr = self.address.text()
        if len(addr) < 5:
            return
        try:
            geolocator = Nominatim(user_agent="recycle_app")
            location = geolocator.geocode(addr)
            if location:
                self.lat = location.latitude
                self.lon = location.longitude
                m = folium.Map(location=[self.lat,self.lon], zoom_start=16)
                folium.Marker([self.lat,self.lon],
                              tooltip="Your Location",
                              icon=folium.Icon(color="green")).add_to(m)
                m.save("map.html")
                self.map_view.setUrl(QUrl.fromLocalFile(os.path.abspath("map.html")))
        except:
            pass

    def upload_image(self):
        file,_ = QFileDialog.getOpenFileName(self,"Select Image","","Images (*.png *.jpg *.jpeg)")
        if file:
            self.image_path = file

    def submit_order(self):
        if not hasattr(self,"lat") or not self.name.text():
            QMessageBox.warning(self,"Error","Enter valid name and address")
            return
        mat = self.type_box.currentText()
        price_per_kg = MATERIAL_PRICES.get(mat,0)
        total_price = self.weight.value() * price_per_kg
        order = {
            "name": self.name.text(),
            "address": self.address.text(),
            "type": mat,
            "weight": self.weight.value(),
            "price_per_kg": price_per_kg,
            "total_price": total_price,
            "image": self.image_path,
            "status":"Pending",
            "lat": self.lat,
            "lon": self.lon
        }
        orders.append(order)
        QMessageBox.information(self,"Done","Order Sent Successfully")
        self.name.clear()
        self.address.clear()

    def go_back(self):
        self.home = RoleScreen()
        self.home.show()
        self.close()

# -------------------------
# Admin Login
# -------------------------
class AdminLogin(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Admin Login")
        self.resize(300,180)
        layout = QVBoxLayout()
        layout.setSpacing(5)
        layout.setContentsMargins(10,10,10,10)
        self.pass_input = QLineEdit()
        self.pass_input.setEchoMode(QLineEdit.Password)
        login_btn = QPushButton("Login")
        login_btn.clicked.connect(self.check)
        layout.addWidget(QLabel("Enter Admin Password"))
        layout.addWidget(self.pass_input)
        layout.addWidget(login_btn)
        self.setLayout(layout)

    def check(self):
        if self.pass_input.text() == ADMIN_PASSWORD:
            self.admin = AdminScreen()
            self.admin.show()
            self.close()
        else:
            QMessageBox.warning(self,"Error","Wrong Password")

# -------------------------
# Admin Screen مع عرض كل التفاصيل + التوصيل
# -------------------------
class AdminScreen(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Admin Panel")
        self.resize(700,550)
        self.layout = QVBoxLayout()
        self.layout.setSpacing(5)
        self.layout.setContentsMargins(10,10,10,10)

        self.list_widget = QListWidget()
        self.load_orders()

        accept_btn = QPushButton("✔ Accept & Delivery")
        reject_btn = QPushButton("✖ Reject")
        accept_btn.clicked.connect(self.accept_delivery)
        reject_btn.clicked.connect(self.reject)

        self.layout.addWidget(self.list_widget)
        self.layout.addWidget(accept_btn)
        self.layout.addWidget(reject_btn)
        self.setLayout(self.layout)

    def load_orders(self):
        self.list_widget.clear()
        for o in orders:
            self.list_widget.addItem(
                f"{o['name']} | {o['address']} | {o['type']} | {o['weight']}kg | "
                f"{o['price_per_kg']} EGP/kg | Total: {o['total_price']} EGP | {o['status']}"
            )

    def accept_delivery(self):
        row = self.list_widget.currentRow()
        if row >= 0:
            orders[row]["status"] = "Accepted ✔"
            self.load_orders()
            self.show_delivery(orders[row])

    def reject(self):
        row = self.list_widget.currentRow()
        if row >= 0:
            orders[row]["status"] = "Rejected ✖"
            self.load_orders()

    def show_delivery(self, order):
        self.delivery_win = QWidget()
        self.delivery_win.setWindowTitle("Delivery Map")
        self.delivery_win.resize(600,500)
        layout = QVBoxLayout()
        layout.setContentsMargins(5,5,5,5)
        layout.setSpacing(5)

        map_view = QWebEngineView()
        m = folium.Map(location=[order["lat"],order["lon"]], zoom_start=16)
        folium.Marker([order["lat"],order["lon"]], tooltip=f"{order['name']}", icon=folium.Icon(color="blue")).add_to(m)
        m.save("delivery_map.html")
        map_view.setUrl(QUrl.fromLocalFile(os.path.abspath("delivery_map.html")))
        layout.addWidget(map_view)

        if order["image"]:
            pix = QPixmap(order["image"]).scaled(200,200, Qt.KeepAspectRatio)
            lbl = QLabel()
            lbl.setPixmap(pix)
            layout.addWidget(lbl)

        fee_lbl = QLabel(f"Delivery Fee: {DELIVERY_FEE} EGP")
        layout.addWidget(fee_lbl)

        self.delivery_win.setLayout(layout)
        self.delivery_win.show()

# -------------------------
# تشغيل التطبيق
# -------------------------
app = QApplication(sys.argv)
window = RoleScreen()
window.show()
sys.exit(app.exec_())
