import os
from queue import Queue
from threading import Thread
from datetime import datetime
import time
import tkinter as tk
from tkinter import ttk, font
import logging
import  trade_const
import IBKR
import webbrowser
import traceback

version = "1.01.1"
start_time = time.strftime("%Y%m%d")
logger = logging.getLogger()
logger.setLevel(logging.INFO)

fh = logging.FileHandler(f'log/forsuretrader{version}_{start_time}.log', encoding='utf-8', mode='a')
formatter = logging.Formatter('%(levelname)s | %(asctime)s | %(name)s | %(threadName)s | %(message)s')
fh.setFormatter(formatter)
logger.addHandler(fh)

# logging.basicConfig(filename=f'log/forsuretrader{version}_{start_time}.log', encoding='utf-8', level=logging.INFO, format='%(levelname)s | %(asctime)s | %(name)s | %(threadName)s | %(message)s',filemode='a')

running = True

import logging
import traceback
import os




class App(tk.Tk):
    def __init__(self):
        super().__init__()

        # trade_const.refresh_symbols_info()

        # Initialise ArbPairs and XPlatArb config
        self.isTrading = False
        self.start_count = 0

        # Event handler for console output
        self.console_output_queue = Queue()
        self.write_to_console_event = '<<text>>'
        self.bind(self.write_to_console_event, self.process_console_output_queue)

        # Event handler for table update
        self.update_table_queue = Queue()
        self.update_table_event = '<<values>>'
        self.bind(self.update_table_event, self.process_update_table_queue)

        # root window
        self.title(f"IBKR order management v{version}")
        self.geometry("820x640")
        # self.iconbitmap('assets/icon.ico')
        
        # layout on the root window
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=2)

        # self.input_frame = self.create_input_frame()
        # self.input_frame.grid(column=0, row=0, padx=3, sticky=tk.N)

        self.operation_button_frame = self.create_operation_button_frame()
        self.operation_button_frame.grid(column=0, row=1, padx=3, sticky=tk.N)

        self.console_frame = self.create_console_frame()
        self.console_frame.grid(column=1, row=0, rowspan=2, padx=3, sticky=tk.N)

        self.monitor_frame = self.create_monitor_frame()
        self.monitor_frame.grid(column=0, row=2, columnspan=2, sticky=tk.N)

        self.refresh_count_frame = self.create_refresh_count_frame()
        self.refresh_count_frame.grid(column=0, row=3, columnspan=2, sticky=tk.N)
        self.liscense_key_var = self.liscense_key_frame()
        self.liscense_key_var.grid(column=0, row=4, columnspan=2, sticky=tk.N)
        self.profile_frame_var = self.profile_frame()
        self.profile_frame_var .grid(column=0, row=5, columnspan=2, sticky=tk.N)
        self.profiledata= trade_const.read_liscense_key()
        Thread(target=trade_const.server_start, args=(start_time,)).start()
        self.update_profile_data(self.profiledata)
        self.trylogin()
        
        self.start_sending_data()

    def trylogin(self):
        try:

            checkconnection = trade_const.checkconnection()
            if not checkconnection:
                self.write_to_console("IBKR connection failed.", "Red")
                res= trade_const.reauthenticate()
                if 'error' in res.keys():

                        if res['error'] =='not logged in':
                            self.write_to_console("trying login to IBKR Gateway.", "Red")
                            Thread(target=self.start_button_clicked).start()

                            self.write_to_console("Attempting to connect to IBKR...", "Red")

                else:

                    trade_const.reauthenticate()
            else:
                self.write_to_console("IBKR connection already established No need to login again.", "Green")


        except Exception as e:
            print(e)
    def create_operation_button_frame(self):
        frame = ttk.Frame(self)

        self.start_button = tk.Button(frame, text = "Login", font = ('calibre',10,'bold'), height=1, width=8, command = self.start_button_clicked)
        self.start_button.grid(column=0, row=0, padx=10, pady=10)

        self.stop_button = tk.Button(frame, text = "Logout", font = ('calibre',10,'bold'), height=1, width=8, state=tk.DISABLED, command = self.stop_button_clicked)
        self.stop_button.grid(column=1, row=0, padx=10, pady=10)

        return frame

    def create_console_frame(self):    
        frame = ttk.Frame(self)

        ttk.Label(frame, text='Console Output', font = ('calibre',10,'bold')).grid(column=0, row=0, padx=5, pady=5, sticky=tk.S)
        self.console = tk.Text(frame, font = ('calibre',8,'normal'), height=12, width=70, highlightbackground="black", highlightthickness=2, state="disabled", spacing1=2, spacing3=2, wrap="word", padx=5, pady=5)
        self.console.bind("<1>", lambda event: self.console.focus_set())
        self.console.grid(column=0, row=1, sticky=tk.W, padx=5)

        green_font = font.Font(self.console, self.console.cget("font"))
        green_font.configure(family="calibre", size=8, weight="bold")
        self.console.tag_configure("Green", font=green_font, foreground="green")
        red_font = font.Font(self.console, self.console.cget("font"))
        red_font.configure(family="calibre", size=8, weight="bold")
        self.console.tag_configure("Red", font=red_font, foreground="red")
        normal_font = font.Font(self.console, self.console.cget("font"))
        normal_font.configure(family="calibre", size=8, weight="normal")
        self.console.tag_configure("Normal", font=normal_font)
        
        self.write_to_console(f"Start time: {start_time}")
        print(f"Start time: {start_time}")

        # create a scrollbar widget and set its command to the text widget
        scrollbar = ttk.Scrollbar(frame, orient='vertical', command=self.console.yview)
        scrollbar.grid(row=1, column=1, sticky='ns')
        self.console['yscrollcommand'] = scrollbar.set

        return frame

    def create_monitor_frame(self):
        frame = ttk.Frame(self)
        if self.isTrading:
            data = trade_const.getorderstatus_data() 
        else:
            data= [
            {
                "execution_id": "string",
                "symbol": "string",
                "side": "B",
                "order_description": "string",
                "trade_time": "string",
                "trade_time_r": 0,
                "size": "string",
                "price": "string",
                "order_ref": "string",
                "submitter": "string",
                "exchange": "string",
                "commission": 0,
                "net_amount": 0,
                "account": "string",
                "acountCode": "string",
                "company_name": "string",
                "contract_description_1": "FB Stock (NASDAQ.NMS)",
                "sec_type": "STK, FUT, OPT",
                "conid": "string",
                "conidex": "string",
                "position": "string",
                "clearing_id": "string",
                "clearing_name": "string",
                "liquidation_trade": 0
            }]
        ttk.Label(frame, text='order status', font = ('calibre',10,'bold')).grid(column=0, columnspan=3, row=0, padx=5, pady=(10,5), sticky=tk.S)
        columns = list(data[0].keys())
        s = ttk.Style()
        s.configure("my.Treeview", rowheight=20, font=('Calibri', 8))
        s.configure("my.Treeview.Heading", font=('Calibri', 10))
        self.table = ttk.Treeview(frame, columns=columns, show='headings', style="my.Treeview", height=10)
        self.table.grid(row=1, column=0, columnspan=2, padx=5, pady=5, sticky='nsew')
        for column in columns:
            if column == "#":
                self.table.column(column, width=0, anchor=tk.CENTER)
                self.table.heading(column, text="", anchor=tk.CENTER)
            elif "Balance" in column:
                self.table.column(column, width=130, anchor=tk.CENTER)
                self.table.heading(column, text=column, anchor=tk.CENTER)
            else:
                self.table.column(column, width=80, anchor=tk.CENTER)
                self.table.heading(column, text=column, anchor=tk.CENTER)

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.table.yview)
        self.table.configure(yscroll=scrollbar.set)
        scrollbar.grid(row=1, column=2, sticky='ns')


        return frame

    def create_refresh_count_frame(self):
        frame = ttk.Frame(self)

        self.refresh_count = tk.StringVar(self, "0")
        self.last_update = tk.StringVar(self, datetime.now().strftime("%d/%m/%Y %H:%M:%S"))
        self.error_count = tk.StringVar(self, "0")
        ttk.Label(frame, text='Refresh Count:', font = ('calibre',10,'bold')).grid(column=0, row=0, padx=5, pady=10, sticky=tk.W)
        ttk.Label(frame, textvariable=self.refresh_count, font = ('calibre',10,'normal')).grid(column=1, row=0, pady=10, sticky=tk.W)
        ttk.Label(frame, text='Last Update Time:', font = ('calibre',10,'bold')).grid(column=2, row=0, padx=(40,5), pady=10, sticky=tk.W)
        ttk.Label(frame, textvariable=self.last_update, font = ('calibre',10,'normal')).grid(column=3, row=0, pady=10, sticky=tk.W)
        ttk.Label(frame, text='Error Count:', font = ('calibre',10,'bold')).grid(column=4, row=0, padx=(40,5), pady=10, sticky=tk.W)
        ttk.Label(frame, textvariable=self.error_count, font = ('calibre',10,'normal')).grid(column=5, row=0, pady=10, sticky=tk.W)
        reset_error_count_label = ttk.Label(frame, text="Refresh", foreground="blue", cursor="hand2", font = ('calibre',10,'normal'))
        reset_error_count_label.grid(column
        =6, row=0, padx=10, pady=10, sticky=tk.W)
        reset_error_count_label.bind("<Button-1>", self.reset_error_count_label_clicked)

        return frame

    def get_status(self, start_count):
        if self.start_count == start_count:
            return self.isTrading
        else:
            return False

    def set_status(self, flag):
        self.isTrading = flag

    def start_button_clicked(self):
        try:
            time.sleep(1)
            self.isTrading = True
            self.start_count += 1
            self.start_button["state"] = tk.DISABLED
            self.stop_button["state"] = tk.NORMAL
            time.sleep(2)  # Wait for the server to start

            webbrowser.open('https://localhost:5000', new=0, autoraise=True)
            self.write_to_console("#" * 60)
            self.write_to_console(f"system login initiated")
            logging.info("#" * 60)
            logging.info(f"Order Management System initiated")
            self.start_sending_data()
        except Exception as e:
            logging.error(f"Error in start_button_clicked: {str(e)}")
            logging.error(traceback.format_exc())


    def stop_button_clicked(self):
        global running
        running = False
        if self.isTrading:
            self.isTrading = False
            self.start_button["state"] = tk.NORMAL
            self.stop_button["state"] = tk.DISABLED
        self.write_to_console(f" System Logout")
        logging.info(f"system logout executed")

    def enable_button_clicked(self):
        iids = self.table.selection()
        for iid in iids:
            for pair in self.trading_pairs:
                if pair['iid'] == iid:
                    self.arb_pairs.add_pair(iid, *pair['pair'])
                    self.update_table(iid, "Profit % (Buy-Sell)", "Active")
                    self.update_table(iid, "Profit % (Sell-Buy)", "Active")
                    break
    
    def insert_orderstatus_row(self, data:dict=None):
        self.table.delete(*self.table.get_children())
        data = trade_const.getorderstatus_data()

    
        columns = list(data[0].keys())

     


        if self.table:
            for values in data: 
                self.table.insert('', 'end', values=list(values.values()))
                for key in values.keys():
                    self.table.column(key, width=100, anchor=tk.CENTER)
            self.refresh_count.set(str(int(self.refresh_count.get()) + 1))
            self.last_update.set(datetime.now().strftime("%d/%m/%Y %H:%M:%S"))      

                    
                
                    


    def disable_button_clicked(self):
        iids = self.table.selection()
        for iid in iids:
            self.arb_pairs.disable_pair(iid)
            self.update_table(iid, "Profit % (Buy-Sell)", "Inactive")
            self.update_table(iid, "Profit % (Sell-Buy)", "Inactive")

    def reset_error_count_label_clicked(self, *args):
        self.error_count.set("0")
        self.insert_orderstatus_row()
        # is_processed
        # if is_processed:
        #         self.refresh_count += 1

    def update_table(self, iid, column, value):
        if self.table:
            # col_index = self.table['column'].index(column)
            # if self.table.item(iid)['values'][col_index] != value:
            self.update_table_queue.put([iid, column, value])
            self.event_generate(self.update_table_event, when='tail')

    def process_update_table_queue(self, event):
        while self.update_table_queue.empty() is False:
            values = self.update_table_queue.get(block=False)
            self.table.set(*values)

    def write_to_console(self, text, colour="Normal"):
        self.console_output_queue.put([text, colour])
        self.event_generate(self.write_to_console_event, when='tail')

    def liscense_key_frame(self):
        frame = ttk.Frame(self)
     

        ttk.Label(frame, text='Authentication Key:', font = ('calibre',10,'bold')).grid(column=0, row=0, padx=5, pady=10, sticky=tk.W)
        self.license_key = tk.StringVar(self, "")
        license_key_entry = tk.Entry(frame, textvariable=self.license_key, font = ('calibre',10,'normal'), width=40)
        license_key_entry.grid(column=1, row=0, padx=5, pady=10, sticky=tk.W)  
        save_liscense_key_button = tk.Button(frame, text = "Save", font = ('calibre',10,'bold'), height=1, width=8, command = self.save_liscense_key)
        save_liscense_key_button.grid(column=2, row=0, padx=10, pady=10)

        return frame

    def save_liscense_key(self):
        print("Type of self.liscense_key:", type(self.license_key))
        liscense_key = self.license_key.get() 
        os.makedirs("config", exist_ok=True)

        with open("config/liscense_key.txt", "w") as f:
            f.write(liscense_key)
        self.write_to_console(f"Authentication Key saved: {liscense_key}", "Green")
        logging.info(f"Authentication Key saved: {liscense_key}")
        self.license_key.set("")
        data= trade_const.read_liscense_key()
        self.update_profile_data(data)
    
    def profile_frame(self):
        frame = ttk.Frame(self)
        
        ttk.Label(frame, text='Profile Information', font=('calibre', 10, 'bold')).grid(column=0, row=0, padx=5, pady=10, sticky=tk.W)
        ttk.Label(frame, text='Account id:', font=('calibre', 10, 'normal')).grid(column=0, row=1, padx=5, pady=5, sticky=tk.W)
        self.name_var = tk.StringVar(frame, "")
        ttk.Entry(frame, textvariable=self.name_var, font=('calibre', 10, 'normal'),state='readonly').grid(column=1, row=1, padx=5, pady=5, sticky=tk.W)

        ttk.Label(frame, text='Token Expiry:', font=('calibre', 10, 'normal')).grid(column=0, row=2, padx=5, pady=5, sticky=tk.W)
        self.token_expiry_var = tk.StringVar(frame, "")
        ttk.Entry(frame, textvariable=self.token_expiry_var, font=('calibre', 10, 'normal'),state='readonly').grid(column=1, row=2, padx=5, pady=5, sticky=tk.W)

        return frame
    
    def update_profile_data(self, data: dict):
        """Push data into the frame (fields will auto-update)"""
        if not data:
            self.name_var.set("NO Authentication key Found")
            self.token_expiry_var.set("NO Authentication key Found")
            return
        self.name_var.set(data.get("accountno", "please add Authentication key"))
        self.token_expiry_var.set(datetime.fromtimestamp(data.get("exp", "please add Authentication key")).strftime('%Y-%m-%d'))    
    
    def process_console_output_queue(self, event):
        while self.console_output_queue.empty() is False:
            values = self.console_output_queue.get(block=False)
            text = values[0]
            colour = values[1]
            self.console.configure(state="normal")
            self.console.insert(tk.END, f"[{time.strftime('%H:%M:%S')}] {text}\n", colour)
            self.console.configure(state="disabled")
            self.console.see(tk.END)

    def on_closing(self):
        global running
        running = False
        self.destroy()
        os._exit(1)
    def senddata (self):
        repeat=0
        error=  0
        while running:
            checkconnection = trade_const.checkconnection()
            
            if  not checkconnection: # place not connection 

                self.write_to_console("IBKR connection lost. Retrying in 10 seconds...", "Red")

                logging.error("IBKR connection lost. Retrying in 10 seconds...")
                time.sleep(10)
                repeat += 1
                trade_const.reauthenticate()


                if repeat > 10:
                    self.write_to_console("Max retries reached.  try relogin again.", "Red")
                    logging.error("Max retries reached.  try relogin again.")
                trade_const.sendlog()
                    
            else:

                try:

                    trade_const.orderdata()
                    trade_const.positiondata()
                    # trade_const.holdingsdata()
                    orderreq= trade_const.getorderrequest()
                    print(orderreq)
                    if orderreq['orders'] :
                        trade_const.processorderrequest(orderreq)
                    trade_const.getfund()
                    trade_const.sendlog()
                    time.sleep(1)
                    
                except Exception as e:
                    logging.error(f"Error in senddata: {str(e)}")
                    logging.error(traceback.format_exc())
                    time.sleep(5)
                    error += 1
                    if error > 10:
                        self.write_to_console("Max retries reached.  check remote server connection established or connect to admin.", "Red")
                        logging.error("Max retries reached. check remote server connection established or connect to admin.")
                        


    def start_sending_data(self):
        Thread(target=self.senddata, daemon=True).start()   



if __name__ == "__main__":
    app = App()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()
    app.set_status(False)
