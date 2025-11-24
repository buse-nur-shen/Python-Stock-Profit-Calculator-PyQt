import sys
from PyQt6.QtCore import QDate
from PyQt6.QtWidgets import QLabel, QComboBox, QCalendarWidget, QDialog, QApplication, QGridLayout, QSpinBox, QTabWidget, QCheckBox
from datetime import datetime, timedelta
import csv

class StockTradeProfitCalculator(QDialog):

    def __init__(self):
        super().__init__()

        # setting up dictionary of Stocks
        self.data = self.make_data()

        # Check if 'Amazon' exists, if not, handle it gracefully
        if 'Amazon' in self.data:
            dates_sorted = sorted(self.data['Amazon'].keys())
            last_date_tuple = dates_sorted[-1]
            last_date = datetime(*last_date_tuple)
            self.sellCalendarDefaultDate = last_date_tuple

            # purchase = 2 weeks before last date
            purchase_date_dt = last_date - timedelta(weeks=2)
            self.buyCalendarDefaultDate = (
                purchase_date_dt.year, purchase_date_dt.month, purchase_date_dt.day
            )
        else:
            print("Amazon not found. Available stocks:", self.data.keys())
            today = datetime.now()
            self.sellCalendarDefaultDate = (today.year, today.month, today.day)
            self.buyCalendarDefaultDate = self.sellCalendarDefaultDate

        # Widgets
        self.stockLabel = QLabel("Select Stock:") # Label for stock selection
        self.stockComboBox = QComboBox() # Dropdown to choose a stock
        stock_names_sorted = sorted(list(self.data.keys()))
        self.stockComboBox.addItems(stock_names_sorted)  # Add stocks to dropdown

        self.quantityLabel = QLabel("Quantity Purchased:") # Label for quantity
        self.quantitySpinBox = QSpinBox() # SpinBox for quantity
        self.quantitySpinBox.setRange(1, 100000) # Min and max quantity
        self.quantitySpinBox.setValue(1) # Default quantity

        self.purchaseLabel = QLabel("Select Purchase Date:") # Label for purchase date
        self.purchaseCalendar = QCalendarWidget() # Calendar widget
        self.purchaseCalendar.setSelectedDate(QDate(*self.buyCalendarDefaultDate))

        self.sellLabel = QLabel("Select Sell Date:") # Label for sell date
        self.sellCalendar = QCalendarWidget() # Calendar widget
        self.sellCalendar.setSelectedDate(QDate(*self.sellCalendarDefaultDate))

        self.purchaseTotalLabel = QLabel("Purchase Total: 0.00") # Show purchase total
        self.sellTotalLabel = QLabel("Sell Total: 0.00") # Show sell total
        self.profitLabel = QLabel("Profit/Loss: 0.00") # Show profit/loss

        # Tabs
        self.tabs = QTabWidget()  # Main tab widget

        # Tab1 setup
        self.tab1 = QDialog()
        self.tab1_layout = QGridLayout()
        self.tab1.setLayout(self.tab1_layout)

        # Tab2 setup
        self.tab2 = QDialog()
        self.tab2_layout = QGridLayout()
        self.tab2.setLayout(self.tab2_layout)

        # Add widgets to Tab1 layout
        self.tab1_layout.addWidget(self.stockLabel, 0, 0)
        self.tab1_layout.addWidget(self.stockComboBox, 0, 1)
        self.tab1_layout.addWidget(self.quantityLabel, 1, 0)
        self.tab1_layout.addWidget(self.quantitySpinBox, 1, 1)
        self.tab1_layout.addWidget(self.purchaseLabel, 2, 0)
        self.tab1_layout.addWidget(self.purchaseCalendar, 3, 0, 1, 2)
        self.tab1_layout.addWidget(self.sellLabel, 4, 0)
        self.tab1_layout.addWidget(self.sellCalendar, 5, 0, 1, 2)
        self.tab1_layout.addWidget(self.purchaseTotalLabel, 6, 0, 1, 2)
        self.tab1_layout.addWidget(self.sellTotalLabel, 7, 0, 1, 2)
        self.tab1_layout.addWidget(self.profitLabel, 8, 0, 1, 2)

        # Tab2 Checkboxes
        row = 0
        col = 0
        self.tab2Checkboxes = []  # List to track checkboxes
        for i, stock in enumerate(stock_names_sorted):
            checkbox = QCheckBox(stock)           # Create a checkbox for each stock
            self.tab2_layout.addWidget(checkbox, row, col)
            self.tab2Checkboxes.append(checkbox)  # Add checkbox to list
            col += 1
            if col > 2:  # 3 columns, then move to next row
                col = 0
                row += 1

        # Add calendar under checkboxes in Tab2
        self.tab2Calendar = QCalendarWidget()
        row += 1
        self.tab2_layout.addWidget(self.tab2Calendar, row, 0, 1, 3)  # Span 3 columns
        self.tab2Calendar.setSelectedDate(QDate(*self.sellCalendarDefaultDate))  # Default date

        # Label to show selected stocks' values
        row += 1
        self.tab2ResultLabel = QLabel("")
        self.tab2_layout.addWidget(self.tab2ResultLabel, row, 0, 1, 3)

        # Connect calendar and checkbox changes to updateTab2
        self.tab2Calendar.selectionChanged.connect(self.updateTab2)
        for cb in self.tab2Checkboxes:
            cb.stateChanged.connect(self.updateTab2)

        # Add tabs to main tab widget
        self.tabs.addTab(self.tab1, "Main")
        self.tabs.addTab(self.tab2, "Compare")

        # Main layout
        main_layout = QGridLayout()
        main_layout.addWidget(self.tabs, 0, 0)
        self.setLayout(main_layout)

        # Connect Tab1 signals to updateUi
        self.stockComboBox.currentTextChanged.connect(self.updateUi)
        self.quantitySpinBox.valueChanged.connect(self.updateUi)
        self.purchaseCalendar.selectionChanged.connect(self.updateUi)
        self.sellCalendar.selectionChanged.connect(self.updateUi)

        # Initial updates
        self.updateUi()
        self.updateTab2()

    def updateUi(self):
        try:
            stock_name = self.stockComboBox.currentText()
            quantity = self.quantitySpinBox.value()

            purchase_qdate = self.purchaseCalendar.selectedDate()
            sell_qdate = self.sellCalendar.selectedDate()
            purchase_date = (purchase_qdate.year(), purchase_qdate.month(), purchase_qdate.day())
            sell_date = (sell_qdate.year(), sell_qdate.month(), sell_qdate.day())

            stock_data = self.data.get(stock_name, {})
            purchase_price = stock_data.get(purchase_date)
            sell_price = stock_data.get(sell_date)

            # Calculate and display purchase total
            if purchase_price is not None:
                purchase_total = purchase_price * quantity
                self.purchaseTotalLabel.setText(f"Purchase Total: ${purchase_total:.2f}")
            else:
                self.purchaseTotalLabel.setText("Purchase Total: N/A")

            # Calculate and display sell total
            if sell_price is not None:
                sell_total = sell_price * quantity
                self.sellTotalLabel.setText(f"Sell Total: ${sell_total:.2f}")
            else:
                self.sellTotalLabel.setText("Sell Total: N/A")

            # Calculate profit/loss
            if purchase_price is not None and sell_price is not None:
                profit = sell_total - purchase_total
                self.profitLabel.setStyleSheet("color: green;" if profit >= 0 else "color: red;")
                self.profitLabel.setText(f"Profit/Loss: ${profit:.2f}")
            else:
                self.profitLabel.setStyleSheet("color: black;")
                self.profitLabel.setText("Profit/Loss: N/A")
        except Exception as e:
            print(f"Error in updateUi: {e}")

    def updateTab2(self):
        selected_date_qdate = self.tab2Calendar.selectedDate()
        date_tuple = (selected_date_qdate.year(),
                      selected_date_qdate.month(),
                      selected_date_qdate.day())

        # Get all checked stocks
        selected_stocks = [cb.text() for cb in self.tab2Checkboxes if cb.isChecked()]

        if not selected_stocks:
            self.tab2ResultLabel.setText("No stock selected")
            return

        # Display each selected stock's price
        result_text = ""
        for stock in selected_stocks:
            price = self.data.get(stock, {}).get(date_tuple)
            if price is not None:
                result_text += f"{stock}: ${price:.2f}\n"
            else:
                result_text += f"{stock}: N/A\n"

        self.tab2ResultLabel.setText(result_text)

    def make_data(self):
        '''
        This code reads the stock market CSV file and generates a dictionary structure.
        :return: a dictionary of dictionaries
        '''
        data = {}
        try:
            with open('Stock_Market_Dataset.csv', mode='r') as file:
                reader = csv.DictReader(file)
                stock_names = reader.fieldnames[1:]  # All columns except 'Date' are stock names

                for row in reader:
                    date_string = row['Date']
                    date_tuple = self.string_date_into_tuple(date_string)

                    for stock in stock_names:
                        price = row[stock].replace(',', '')
                        try:
                            price = float(price)
                        except ValueError:
                            price = 0.0

                        if stock not in data:
                            data[stock] = {}

                        data[stock][date_tuple] = price

            print("Data loaded successfully.")
            print(f"Stocks available: {stock_names}")  # Debugging: Print all available stock names

        except Exception as e:
            print(f"Error reading data: {e}")
        return data

    def string_date_into_tuple(self, date_string):
        '''
        Converts a date in string format (e.g., "2024-02-02") into a tuple (year, month, day).
        :return: tuple representing the date
        '''
        try:
            if '-' in date_string:
                date_obj = datetime.strptime(date_string, "%d-%m-%Y")
            else:
                date_obj = datetime.strptime(date_string, "%m/%d/%Y")
            return date_obj.year, date_obj.month, date_obj.day
        except ValueError:
            print(f"Error parsing date: {date_string}")
            return None

# This is complete
if __name__ == '__main__':
    app = QApplication(sys.argv)
    stock_calculator = StockTradeProfitCalculator()
    stock_calculator.show()

    sys.exit(app.exec())
