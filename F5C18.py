from tkinter import *
root = Tk()
root.title("Calculator")
b = 0

def button_click(value):
    entry.insert(END, value)

def button_clear():
    entry.delete(0, END)

def button_equal():
    try:
        result = str(eval(entry.get()))
        entry.delete(0, END)
        entry.insert(0, result)
    except:
        entry.delete(0, END)
        entry.insert(0, "Error")

entry = Entry(root, width=20, font=("Arial", 16), borderwidth=2, relief="ridge")
entry.grid(row=0, column=0, columnspan=4, padx=5, pady=5)

for r in range(3):
    for c in range(3):
        b = b + 1
        Button(root, text=str(b), width=5, font=("Arial", 12),
               borderwidth=1, command=lambda x=b: button_click(x)).grid(row=r+1, column=c)

Button(root, text="0", width=5, font=("Arial", 12),
       borderwidth=1, command=lambda: button_click(0)).grid(row=4, column=0)
Button(root, text="C", width=5, font=("Arial", 12),
       borderwidth=1, command=button_clear).grid(row=4, column=1)
Button(root, text="=", width=5, font=("Arial", 12),
       borderwidth=1, command=button_equal).grid(row=4, column=2)

# Operator buttons on column 3
Button(root, text="+", width=5, font=("Arial", 12),
       borderwidth=1, command=lambda: button_click("+")).grid(row=1, column=3)
Button(root, text="-", width=5, font=("Arial", 12),
       borderwidth=1, command=lambda: button_click("-")).grid(row=2, column=3)
Button(root, text="*", width=5, font=("Arial", 12),
       borderwidth=1, command=lambda: button_click("*")).grid(row=3, column=3)
Button(root, text="/", width=5, font=("Arial", 12),
       borderwidth=1, command=lambda: button_click("/")).grid(row=4, column=3)

root.mainloop()
