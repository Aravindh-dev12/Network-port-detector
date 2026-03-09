import customtkinter as ctk
import subprocess
import threading
import re
import time

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")


class Scanner(ctk.CTk):

    def _init_(self):
        super()._init_()

        self.title("Network Service Scanner")
        self.geometry("1000x650")

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        title = ctk.CTkLabel(self, text="Network Service Scanner",
                             font=("Segoe UI", 32, "bold"))
        title.grid(row=0, column=0, pady=(30,10))

        top = ctk.CTkFrame(self)
        top.grid(row=1, column=0, pady=10)

        self.target = ctk.CTkEntry(
            top,
            width=400,
            height=40,
            placeholder_text="Enter IP or Domain"
        )
        self.target.grid(row=0, column=0, padx=10)

        self.scan_btn = ctk.CTkButton(
            top,
            text="Start Scan",
            width=120,
            command=self.start_scan
        )
        self.scan_btn.grid(row=0, column=1)

        self.status = ctk.CTkLabel(self, text="Idle", font=("Segoe UI",12))
        self.status.grid(row=1, column=0, pady=(50,0))

        info = ctk.CTkFrame(self)
        info.grid(row=2, column=0, padx=80, pady=10, sticky="ew")

        self.host = ctk.CTkLabel(info, text="Host: -")
        self.host.grid(row=0, column=0, padx=20)

        self.os = ctk.CTkLabel(info, text="OS: -")
        self.os.grid(row=0, column=1, padx=20)

        self.device = ctk.CTkLabel(info, text="Device: -")
        self.device.grid(row=0, column=2, padx=20)

        self.output = ctk.CTkScrollableFrame(self)
        self.output.grid(row=3, column=0, padx=80, pady=30, sticky="nsew")

        self.output.grid_columnconfigure((0,1,2,3), weight=1)

        headers=["PORT","STATE","SERVICE","VERSION"]

        for i,h in enumerate(headers):
            lbl=ctk.CTkLabel(self.output,text=h,font=("Segoe UI",14,"bold"))
            lbl.grid(row=0,column=i,pady=10)

        self.scanning=False


    def start_scan(self):

        target=self.target.get().strip()

        if not target:
            return

        self.scan_btn.configure(state="disabled")
        self.status.configure(text="Scanning")

        self.scanning=True
        threading.Thread(target=self.animate_status).start()
        threading.Thread(target=self.scan,args=(target,)).start()


    def animate_status(self):

        dots=0

        while self.scanning:

            text="Scanning"+"."*dots
            self.status.configure(text=text)

            dots=(dots+1)%4
            time.sleep(0.5)


    def scan(self,target):

        command=["nmap","-A",target]

        try:

            result=subprocess.check_output(
                command,
                stderr=subprocess.STDOUT,
                text=True
            )

            self.parse(result)

        except Exception as e:

            self.status.configure(text="Error running scan")

        self.scanning=False
        self.scan_btn.configure(state="normal")
        self.status.configure(text="Scan Complete")


    def parse(self,data):

        for widget in self.output.winfo_children():
            if int(widget.grid_info()["row"])>0:
                widget.destroy()

        lines=data.split("\n")

        row=1

        for line in lines:

            if "Nmap scan report" in line:
                self.host.configure(text=line)

            if "Device type:" in line:
                self.device.configure(text=line)

            if "Running:" in line:
                self.os.configure(text=line)

            if re.search(r"\d+/tcp",line):

                parts=line.split()

                port=parts[0]
                state=parts[1]
                service=parts[2]
                version=" ".join(parts[3:])

                values=[port,state,service,version]

                for i,val in enumerate(values):
                    lbl=ctk.CTkLabel(self.output,text=val)
                    lbl.grid(row=row,column=i,pady=5)

                row+=1


if _name=="main_":
    app=Scanner()
    app.mainloop()