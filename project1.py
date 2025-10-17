from tkinter import Tk,Label,Frame,Entry,Button,messagebox,Toplevel,simpledialog,filedialog
from tkinter.ttk import Combobox,Treeview,Style,Scrollbar
import time
from PIL import Image,ImageTk #to show image using this library
import random
import generator
import mailing
import sqlite3
from tkcalendar import Calendar
from datetime import date
import os,shutil,re

generator.generate_tables()
list_logos=['logo.jpg','logo1.jpg','logo2.png','logo3.jpg','logo4.jpg','logo5.png']
#creating a root window
root=Tk()
#making window fullscreen
root.state('zoomed')
root.resizable(width=False,height=False) #window does not change size
root.configure(bg='powder blue') #to give colour of window

def update_time():#to update time after each 1 sec
    dt=time.strftime('%A,%d-%b-%Y ⏰ %r')
    lbl_dt.configure(text=dt)
    root.after(1000,update_time)
    
def update_logo():
    logo=random.choice(list_logos) #pick random logo
    img=Image.open(logo).resize((250,150))
    img_pil=ImageTk.PhotoImage(img,master=root)
    lbl_logo.configure(image=img_pil)
    lbl_logo.image=img_pil
    root.after(1000,update_logo)
def fp_frame():
    def call_main_frame():
        frm.destroy()
        main_frame()
    
    def reset():
        e_acn1.delete(0,'end')
        e_email.delete(0,'end')
        e_adhar.delete(0,'end')

    frm=Frame(root,highlightbackground='black',highlightthickness=1.5)
    frm.configure(bg='green')
    frm.place(relx=0,rely=.18,relwidth=1,relheight=.75)

    def send_otp():
                uacn=e_acn1.get()
                uemail=e_email.get()
                uadhar=e_adhar.get()

                if len(uacn)==0 or len(uemail)==0 or len(uadhar)==0:
                    messagebox.showerror('Forget Password','Empty field are not allowed')
                    return


                if not  re.fullmatch(r'[a-zA-Z0-9_.]+@[a-zA-Z0-9]+\.[a-zA-Z]+',uemail):
                    messagebox.showerror('Forget email','Incorrect format of email')
                    return 
                
                conobj=sqlite3.connect(database='bank.sqlite')
                curobj=conobj.cursor()
                query='select name,email,password from account where acno=? and email=? and adhaar=?'
                curobj.execute(query,(uacn,uemail,uadhar))
                row=curobj.fetchone()
                if row==None:
                    messagebox.showerror('Password Recovery' ,'Record not found')
                else:
                    otp=generator.generate_otp()
                    utext=f'''Dear {row[0]},
                Kindly share otp {otp} with bank to close  your account { uacn} in our bank.
                
                Thanks,
                ABC Bank,kanpur

                '''
                    conobj.close()
                try:
                   mailing.send_close_otp(row[1],'otp to recover password ',utext)
                   messagebox.showinfo('Account','otp has been sent to your email')
                   attempt=1
                   while attempt<=3:
                        uotp=simpledialog.askstring('OTP','Enter OTP')
                        if str(otp)==uotp:
                            messagebox.showinfo('Password Recovery',row[2])
                            break
                        else:
                            messagebox.showerror('Password Recovery','invalid otp')
                            attempt+=1
                            if attempt==3:
                             messagebox.showerror('Password Recovery','max attempts completed,you need to resend otp')
                except Exception as e:
                            print("Email sending error:", e) 
                            msg="Something went wrong,Kindly check internet connectivity or mail id"
                            messagebox.showerror('Account',msg)

                   


    lbl_acn1=Label(frm,text='ACN',font=('arial',20,'bold'),bg='green',fg='white')
    lbl_acn1.place(relx=.3,rely=.2)

    e_acn1=Entry(frm,font=('arial',20,'bold'),bd=5,fg='black')
    e_acn1.place(relx=.35,rely=.2)

    lbl_email=Label(frm,text='Email',font=('arial',20,'bold'),bg='green',fg='white')
    lbl_email.place(relx=.3,rely=.3)

    e_email=Entry(frm,font=('arial',20,'bold'),bd=5,fg='black')
    e_email.place(relx=.36,rely=.3)

    lbl_adhar=Label(frm,text='Adhaar',font=('arial',20,'bold'),bg='green',fg='white')
    lbl_adhar.place(relx=.3,rely=.4)

    e_adhar=Entry(frm,font=('arial',20,'bold'),bd=5,fg='black')
    e_adhar.place(relx=.366,rely=.4)

    btn_otp=Button(frm,text='Send otp',font=('arial',15,'bold'),bd=5,width=10,bg='powder blue',command=send_otp)
    btn_otp.place(relx=.37,rely=.5)

    btn_reset=Button(frm,text='Reset',font=('arial',15,'bold'),bd=5,width=10,bg='powder blue',command=reset)
    btn_reset.place(relx=.49,rely=.5)

    
    
    btn_back=Button(frm,text='⬅️back',font=('arial',15,'bold'),bd=5,command=call_main_frame,bg='powder blue')
    btn_back.place(relx=0,rely=0)


def customer_frame(cust_tup):
        frm=Frame(root,highlightbackground='black',highlightthickness=1.5)
        frm.configure(bg='pink')
        frm.place(relx=0,rely=.18,relwidth=1,relheight=.75)

        def logout():
            frm.destroy()
            main_frame()
          
        def view_details():
            ifrm=Frame(frm,highlightbackground='black',highlightthickness=2)
            ifrm.place(relx=.19,rely=.2,relwidth=.7,relheight=.7)
            ifrm.configure(bg='white')
            
            lbl_title=Label(ifrm,text='This is View details screen',font=('arial',20,'bold'),bg='#ffffff',fg='purple')
            lbl_title.pack()

            conobj=sqlite3.connect(database='bank.sqlite')
            curobj=conobj.cursor()
            query='select* from account where acno=?'
            curobj.execute(query,(cust_tup[0],))
            tup=curobj.fetchone()
            conobj.close()

            details=f'''
            Account no:     {tup[0]}
            Customer Name:  {tup[1]}
            Customer Email: {tup[5]}
            Customer Mob:   {tup[6]}
            Avaliable Bal:  {tup[7]}
            Customer Adr:   {tup[8]}
            ACN Open date:  {tup[10]}
            '''


            lbl_details=Label(ifrm,text=details,
                            font=('arial',20),bg='#ffffff',fg='blue',justify='left',anchor='w')
            lbl_details.place(relx=.2,rely=.2)

        def edit():
            ifrm=Frame(frm,highlightbackground='black',highlightthickness=2)
            ifrm.place(relx=.19,rely=.2,relwidth=.7,relheight=.7)
            ifrm.configure(bg='white')
            
            lbl_title=Label(ifrm,text='This is Edit details screen',font=('arial',20,'bold'),bg='#ffffff',fg='purple')
            lbl_title.pack()

            conobj=sqlite3.connect(database='bank.sqlite')
            curobj=conobj.cursor()
            query='select* from account where acno=?'
            curobj.execute(query,(cust_tup[0],))
            tup=curobj.fetchone()
            conobj.close()

            
            def edit_db():
                uname=e_name.get()
                uemail=e_email.get()
                umob=e_mob.get()
                upass=e_pass.get()

                uadr=e_adr.get()
                uadhar=e_adh.get()
                upan=e_pan.get()
               
                conobj=sqlite3.connect(database='bank.sqlite')
                curobj=conobj.cursor()
                query='update account set name=?,password=?,adhaar=?,mob=?,email=?,pan=?,adr=? where acno=?'
                curobj.execute(query,(uname,upass,uadhar,umob,uemail,upan,uadr,cust_tup[0]))
                conobj.commit()
                conobj.close()
                messagebox.showinfo('Edit Details','Details updated successfully')

            def reset_cust():
                e_name.delete(0,'end')
                e_email.delete(0,'end')
                e_mob.delete(0,'end')
                e_pass.delete(0,'end')
                e_adr.delete(0,'end')
                e_adh.delete(0,'end')
                e_pan.delete(0,'end')

          

            lbl_name=Label(ifrm,text='Name',font=('arial',15,'bold'),bg='white')
            lbl_name.place(relx=.1,rely=.1)

            e_name=Entry(ifrm,bd=5,font=('arial',15))
            e_name.focus()
            e_name.place(relx=.1,rely=.17)

            lbl_email=Label(ifrm,text='Email',font=('arial',15,'bold'),bg='white')
            lbl_email.place(relx=.1,rely=.3)

            e_email=Entry(ifrm,bd=5,font=('arial',15))
            e_email.place(relx=.1,rely=.37)

            lbl_mob=Label(ifrm,text='Mob',font=('arial',15,'bold'),bg='white')
            lbl_mob.place(relx=.1,rely=.5)

            e_mob=Entry(ifrm,bd=5,font=('arial',15))
            e_mob.place(relx=.1,rely=.57)

            lbl_adr=Label(ifrm,text='Address',font=('arial',15,'bold'),bg='white')
            lbl_adr.place(relx=.1,rely=.7)

            e_adr=Entry(ifrm,bd=5,font=('arial',15))
            e_adr.place(relx=.1,rely=.77)

            lbl_pass=Label(ifrm,text='Password',font=('arial',15,'bold'),bg='white')
            lbl_pass.place(relx=.6,rely=.1)

            e_pass=Entry(ifrm,bd=5,font=('arial',15))
            e_pass.place(relx=.6,rely=.17)

            
            lbl_adh=Label(ifrm,text='Adhaar',font=('arial',15,'bold'),bg='white')
            lbl_adh.place(relx=.6,rely=.3)

            e_adh=Entry(ifrm,bd=5,font=('arial',15))
            e_adh.place(relx=.6,rely=.37)

            lbl_pan=Label(ifrm,text='PAN',font=('arial',15,'bold'),bg='white')
            lbl_pan.place(relx=.6,rely=.5)

            e_pan=Entry(ifrm,bd=5,font=('arial',15))
            e_pan.place(relx=.6,rely=.57)

            e_name.insert(0,tup[1])
            e_email.insert(0,tup[5])
            e_mob.insert(0,tup[6])
            e_pan.insert(0,tup[4])
            e_adh.insert(0,tup[3])
            e_adr.insert(0,tup[8])
            e_pass.insert(0,tup[2])

            
            
            btn_update=Button(ifrm,bd=5,font=('arial',15,'bold'),text='Update',bg='powder blue',command=edit_db)
            btn_update.place(relx=.6,rely=.75)

            btn_reset=Button(ifrm,bd=5,font=('arial',15,'bold'),text='Reset',bg='powder blue',command=reset_cust)
            btn_reset.place(relx=.73,rely=.75)
        

        def deposit():
            ifrm=Frame(frm,highlightbackground='black',highlightthickness=2)
            ifrm.place(relx=.19,rely=.2,relwidth=.7,relheight=.7)
            ifrm.configure(bg='white')

            def deposit_db():
                uamt=float(e_amt.get())

                conobj=sqlite3.connect(database='bank.sqlite')
                curobj=conobj.cursor()
                query='select bal from account where acno=?'
                curobj.execute(query,(cust_tup[0],))
                ubal=curobj.fetchone()[0]
                conobj.close()

                conobj=sqlite3.connect(database='bank.sqlite')
                curobj=conobj.cursor()
                query1=' update account set bal=bal+? where acno=?'
                query2='insert into txn_history values(?,?,?,?,?,?)'
                curobj.execute(query1,(uamt,cust_tup[0]))
                curobj.execute(query2,(None,cust_tup[0],uamt,'CR.',ubal+uamt,time.strftime('%d-%m-%Y %r')))

                conobj.commit()
                conobj.close()
                messagebox.showinfo('Deposit',f'Amount{uamt} deposited,Updated Bal:{ubal+uamt}')
                
            lbl_title=Label(ifrm,text='This is Deposit details screen',font=('arial',20,'bold'),bg='#ffffff',fg='purple')
            lbl_title.pack()
            
            lbl_amt=Label(ifrm,text='Amount',font=('arial',20,'bold'),bg='#ffffff',fg='black')
            lbl_amt.place(relx=.3,rely=.2)

            e_amt=Entry(ifrm,bd=5,font=('arial',15))
            e_amt.place(relx=.42,rely=.2)

            
            btn_deposit=Button(ifrm,bd=5,font=('arial',15,'bold'),
                               text='deposit',bg='powder blue',command=deposit_db)
            btn_deposit.place(relx=.42,rely=.35)



        def withdraw():
            ifrm=Frame(frm,highlightbackground='black',highlightthickness=2)
            ifrm.place(relx=.19,rely=.2,relwidth=.7,relheight=.7)
            ifrm.configure(bg='white')
            
            lbl_title=Label(ifrm,text='This is withdraw details screen',font=('arial',20,'bold'),bg='#ffffff',fg='purple')
            lbl_title.pack()

            def withdraw_db():
                uamt=float(e_amt.get())
                conobj=sqlite3.connect(database='bank.sqlite')
                curobj=conobj.cursor()
                query='select bal from account where acno=?'
                curobj.execute(query,(cust_tup[0],))
                ubal=curobj.fetchone()[0]
                conobj.close()
                if ubal>=uamt:


                    conobj=sqlite3.connect(database='bank.sqlite')
                    curobj=conobj.cursor()
                    query1=' update account set bal=bal-? where acno=?'
                    query2='insert into txn_history values(?,?,?,?,?,?)'
                    curobj.execute(query1,(uamt,cust_tup[0]))
                    curobj.execute(query2,(None,cust_tup[0],uamt,'DB.',
                                        ubal-uamt,time.strftime('%d-%m-%Y %r')))

                    conobj.commit()
                    conobj.close()
                    messagebox.showinfo('Withdraw',f'Amount{uamt} withdrawn,Updated Bal:{ubal-uamt}')
                
                else:
                    messagebox.showerror('Withdrawn',f'Insufficient bal:{ubal}')
            
            lbl_amt=Label(ifrm,text='Amount',font=('arial',20,'bold'),bg='#ffffff',fg='black')
            lbl_amt.place(relx=.3,rely=.2)

            e_amt=Entry(ifrm,bd=5,font=('arial',15))
            e_amt.place(relx=.42,rely=.2)

            
            btn_withdraw=Button(ifrm,bd=5,font=('arial',15,'bold'),
                               text='withdraw',bg='powder blue',command=withdraw_db)
            btn_withdraw.place(relx=.42,rely=.35)




        def tranfer():
            ifrm=Frame(frm,highlightbackground='black',highlightthickness=2)
            ifrm.place(relx=.19,rely=.2,relwidth=.7,relheight=.7)
            ifrm.configure(bg='white')
            
            lbl_title=Label(ifrm,text='This is Transfer details screen',font=('arial',20,'bold'),bg='#ffffff',fg='purple')
            lbl_title.pack()
            def transfer_db():
                toacn=e_to.get()
                uamt=float(e_amt.get())

                conobj=sqlite3.connect(database='bank.sqlite')
                curobj=conobj.cursor()
                query='select * from account where acno=?'
                curobj.execute(query,(toacn,))
                to_details=curobj.fetchone()
                conobj.close()
                if to_details==None:
                    messagebox.showerror('Transfer',f'To ACN does not exist:{toacn}')
                    return 

                 
             
                conobj=sqlite3.connect(database='bank.sqlite')
                curobj=conobj.cursor()
                query='select bal from account where acno=?'
                curobj.execute(query,(cust_tup[0],))
                ubal=curobj.fetchone()[0]
                conobj.close()
                if ubal>=uamt:


                    conobj=sqlite3.connect(database='bank.sqlite')
                    curobj=conobj.cursor()
                    query1=' update account set bal=bal-? where acno=?'
                    query2='update account set bal=bal+? where acno=?'

                    query3='insert into txn_history values(?,?,?,?,?,?)'
                    query4='insert into txn_history values(?,?,?,?,?,?)'

                    curobj.execute(query1,(uamt,cust_tup[0]))
                    curobj.execute(query2,(uamt,toacn))
                    curobj.execute(query3,(None,cust_tup[0],uamt,'DB.',ubal-uamt,time.strftime('%d-%m-%Y %r')))
                    curobj.execute(query4,(None,toacn,uamt,'CR.',ubal+uamt,time.strftime('%d-%m-%Y %r')))

                    conobj.commit()
                    conobj.close()
                    messagebox.showinfo('Transfer',f'Amount{uamt} transfered,Updated Bal:{ubal-uamt}')
                
                else:
                    messagebox.showerror('Transfer',f'Insufficient bal:{ubal}')
               
            lbl_to=Label(ifrm,text='To ACN',font=('arial',20,'bold'),bg='#ffffff',fg='black')
            lbl_to.place(relx=.28,rely=.2)

            e_to=Entry(ifrm,bd=5,font=('arial',15,'bold'))
            e_to.place(relx=.4,rely=.2)

            lbl_amt=Label(ifrm,text='Amount',font=('arial',20,'bold'),bg='#ffffff',fg='black')
            lbl_amt.place(relx=.28,rely=.3)

            e_amt=Entry(ifrm,bd=5,font=('arial',15))
            e_amt.place(relx=.4,rely=.3)

            
            btn_transfer=Button(ifrm,bd=5,font=('arial',15,'bold'),
                               text='transfer',bg='powder blue',command=transfer_db)
            btn_transfer.place(relx=.4,rely=.39)

        def view_history():
            ifrm=Frame(frm,highlightbackground='black',highlightthickness=2)
            ifrm.place(relx=.19,rely=.2,relwidth=.7,relheight=.7)
            ifrm.configure(bg='white')
            
            lbl_title=Label(ifrm,text='This is History details screen',font=('arial',20,'bold'),bg='#ffffff',fg='purple')
            lbl_title.pack()

             
            conobj=sqlite3.connect(database='bank.sqlite')
            curobj=conobj.cursor()
            query='select * from txn_history where acno=?'
            curobj.execute(query,(cust_tup[0],))
            txn_date=curobj.fetchall()
            conobj.close()

            tv=Treeview(ifrm)
            tv.place(relx=.1,rely=.1,relwidth=.8,relheight=.8)

            style=Style()
            style.configure('Treeview.Heading',font=('Arial',15,'bold'),foreground='brown')
            sb=Scrollbar(ifrm,orient='vertical',command=tv.yview)
            sb.place(relx=.9,rely=.1,relheight=.8)
            tv.configure(yscrollcommand=sb.set)

            tv['columns']=['txn date','txn amount','txn type','updated bal']
            tv.column('txn date',width=250,anchor='c')
            tv.column('txn amount',width=150,anchor='c')
            tv.column('txn type',width=150,anchor='c')
            tv.column('updated bal',width=150,anchor='c')

            tv.heading('txn date',text='txn date')
            tv.heading('txn amount',text='txn amount')
            tv.heading('txn type',text='txn type')
            tv.heading('updated bal',text='updated bal')

            tv['show']='headings'

            for row in txn_date:
                tv.insert('','end',values=(row[5],row[2],row[3],row[4]))
                tv.insert('','end',values=('','','',''))


        def update_pic():
            filepath=filedialog.askopenfilename()
            #print(filepath)
            shutil.copy(filepath,f'{cust_tup[0]}.jpg')
            img_profile=Image.open(f'{cust_tup[0]}.jpg').resize((200,100))
            img_profilepil=ImageTk.PhotoImage(img_profile,master=root)
            lbl_profilepic=Label(frm,image=img_profilepil)
            lbl_profilepic.image=img_profilepil
            lbl_profilepic.place(relx=0,rely=.1) 

              
        lbl_wel=Label(frm,text=f'Welcome,{cust_tup[1]}',font=('arial',18,'bold'),bd=5,bg='pink')
        lbl_wel.place(relx=0,rely=0)

        btn_logout=Button(frm,text='Logout',font=('arial',15,'bold'),command=logout,bg='powder blue')
        btn_logout.place(relx=.93,rely=0)  
        
        if os.path.exists(f'{cust_tup[0]}.jpg'):
            img_profile=Image.open(f'{cust_tup[0]}.jpg').resize((200,100))
        else:      
            img_profile=Image.open('profile_image.png').resize((200,100))
        img_profilepil=ImageTk.PhotoImage(img_profile,master=root)
        lbl_profilepic=Label(frm,image=img_profilepil)
        lbl_profilepic.image=img_profilepil
        lbl_profilepic.place(relx=0,rely=.1)  

        btn_update_pic=Button(frm,bd=5,font=('arial',15,'bold'),text='🔄',bg='powder blue',command=update_pic)
        btn_update_pic.place(relx=.15,rely=.15)

        btn_details=Button(frm,bd=5,font=('arial',15,'bold'),bg='powder blue',text='View details',width=17,command=view_details)
        btn_details.place(relx=0,rely=.3)

        btn_edit=Button(frm,bd=5,font=('arial',15,'bold'),bg='white',text='Edit  details',width=17,command=edit)
        btn_edit.place(relx=0,rely=.4)

        btn_deposit=Button(frm,bd=5,font=('arial',15,'bold'),bg='green',fg='white',text='Deposit Amt',width=17,command=deposit)
        btn_deposit.place(relx=0,rely=.5)

        btn_withdraw=Button(frm,bd=5,font=('arial',15,'bold'),bg='yellow',text='Withdraw Amt',width=17,command=withdraw)
        btn_withdraw.place(relx=0,rely=.6)

        btn_transfer=Button(frm,bd=5,font=('arial',15,'bold'),bg='red',fg='white',text='Transfer Amt',width=17,command=tranfer)
        btn_transfer.place(relx=0,rely=.7)

        btn_history=Button(frm,bd=5,font=('arial',15,'bold'),bg='powder blue',text='View History',width=17,command=view_history)
        btn_history.place(relx=0,rely=.8)
def admin_frame():
        frm=Frame(root,highlightbackground='black',highlightthickness=1.5)
        frm.configure(bg='pink')
        frm.place(relx=0,rely=.18,relwidth=1,relheight=.75)

        def logout():
            frm.destroy()
            main_frame()
        def open():
            ifrm=Frame(frm,highlightbackground='black',highlightthickness=2)
            ifrm.place(relx=.15,rely=.19,relwidth=.7,relheight=.7)
            ifrm.configure(bg='white')
            
            def save():
                uname=e_name.get()
                uemail=e_email.get()
                umob=e_mob.get()

                uadr=e_adr.get()
                uadhar=e_adh.get()
                upan=e_pan.get()
                udob=e_dob.get()
                ubal=0
                upass=generator.generate_password().replace(' ','')
                uopendate=time.strftime('%d-%b-%Y %r')
                conobj=sqlite3.connect(database='bank.sqlite')
                curobj=conobj.cursor()
                query='insert into account values (?,?,?,?,?,?,?,?,?,?,?)'
                curobj.execute(query,(None,uname,upass,uadhar,upan,uemail,umob,ubal,uadr,udob,uopendate))
                conobj.commit()
                conobj.close()
                messagebox.showinfo('Account','Account opened successfully')
                e_name.delete(0,'end')
                e_email.delete(0,'end')
                e_mob.delete(0,'end')
                e_pan.delete(0,'end')
                e_adh.delete(0,'end')
                e_adr.delete(0,'end')
                e_dob.delete(0,'end')

        
        
         
                
                conobj=sqlite3.connect(database='bank.sqlite')
                curobj=conobj.cursor()
                query='select max(acno) from account'
                curobj.execute(query)
                uacn=curobj.fetchone()[0]


                usub='Account Opened in ABC bank'
                utext=f'''Dear {uname},
                We have successfully opened your account in our bank.
                Your ACN={uacn}
                Your Pass={upass}
                
                Thanks,
                ABC Bank,kanpur

                '''
               
                try:
                   mailing.send_acn_cred(uemail,usub,utext)
                   messagebox.showinfo('Account','Credential has been sent to your email')
                   
                except Exception as e:
                    print("Email sending error:", e) 
                    msg="Something went wrong,Kindly check internet connectivity or mail id"
                    messagebox.showerror('Account',msg)

            def reset_admin():
                e_name.delete(0,'end')
                e_email.delete(0,'end')
                e_mob.delete(0,'end')
                e_adr.delete(0,'end')
                e_dob.delete(0,'end')
                e_adh.delete(0,'end')
                e_pan.delete(0,'end')

          

        

            lbl_title=Label(ifrm,text='This is open account screen',font=('arial',20,'bold'),bg='#ffffff',fg='green')
            lbl_title.pack()

            lbl_name=Label(ifrm,text='Name',font=('arial',15,'bold'),bg='white')
            lbl_name.place(relx=.1,rely=.1)

            e_name=Entry(ifrm,bd=5,font=('arial',15))
            e_name.focus()
            e_name.place(relx=.1,rely=.17)

            lbl_email=Label(ifrm,text='Email',font=('arial',15,'bold'),bg='white')
            lbl_email.place(relx=.1,rely=.3)

            e_email=Entry(ifrm,bd=5,font=('arial',15))
            e_email.place(relx=.1,rely=.37)

            lbl_mob=Label(ifrm,text='Mob',font=('arial',15,'bold'),bg='white')
            lbl_mob.place(relx=.1,rely=.5)

            e_mob=Entry(ifrm,bd=5,font=('arial',15))
            e_mob.place(relx=.1,rely=.57)

            lbl_adr=Label(ifrm,text='Address',font=('arial',15,'bold'),bg='white')
            lbl_adr.place(relx=.1,rely=.7)

            e_adr=Entry(ifrm,bd=5,font=('arial',15))
            e_adr.place(relx=.1,rely=.77)

            lbl_dob=Label(ifrm,text='DOB',font=('arial',15,'bold'),bg='white')
            lbl_dob.place(relx=.6,rely=.1)

            e_dob=Entry(ifrm,bd=5,font=('arial',15))
            e_dob.place(relx=.6,rely=.17)

            lbl_adh=Label(ifrm,text='Adhaar',font=('arial',15,'bold'),bg='white')
            lbl_adh.place(relx=.6,rely=.3)

            e_adh=Entry(ifrm,bd=5,font=('arial',15))
            e_adh.place(relx=.6,rely=.37)

            lbl_pan=Label(ifrm,text='PAN',font=('arial',15,'bold'),bg='white')
            lbl_pan.place(relx=.6,rely=.5)

            e_pan=Entry(ifrm,bd=5,font=('arial',15))
            e_pan.place(relx=.6,rely=.57)

            def open_calendar():
                top=Toplevel(root)
                top.title('Select Date')
                top.geometry('250x240+700+600')
                top.grab_set() #make the calendar model(blocks other windows)

                #create a calendar widget
                cal=Calendar(top,selectmode='day',year=date.today().year,
                             month=date.today().month,day=date.today().day,day_pattern='dd-mm-yyyy')
                cal.pack(pady=2)
                
                #Function to get the selected date
                def pick_date():
                    selected=cal.get_date()
                    e_dob.delete(0,'end')
                    e_dob.insert(0,selected)
                    top.destroy()
                
                Button(top,text='Select',command=pick_date).pack(pady=5)

            btn=Button(ifrm,text='📅',command=open_calendar,bg='powder blue')
            btn.place(relx=.83,rely=.16)

            btn_save=Button(ifrm,bd=5,font=('arial',15,'bold'),text='Save',bg='powder blue',command=save)
            btn_save.place(relx=.6,rely=.75)
       
            btn_reset=Button(ifrm,bd=5,font=('arial',15,'bold'),text='Reset',bg='powder blue',command=reset_admin)
            btn_reset.place(relx=.73,rely=.75)


        def close():
            ifrm=Frame(frm,highlightbackground='black',highlightthickness=2)
            ifrm.place(relx=.15,rely=.19,relwidth=.7,relheight=.7)
            ifrm.configure(bg='white')

            
            def send_otp():
                uacn=e_acn.get()
                conobj=sqlite3.connect(database='bank.sqlite')
                curobj=conobj.cursor()
                query='select email,password from account where acno=?'
                curobj.execute(query,(uacn,))
                row=curobj.fetchone()
                if row==None:
                    messagebox.showerror('View','Record not found')
                    return
                else:
                    otp=generator.generate_otp()
                    #mailing.send_close_otp(row[0],'OTP to close account',msg) 
                    utext=f'''Dear {row[0]},
                Kindly share otp {otp} with bank to close  your account in our bank.
                
                Thanks,
                ABC Bank,kanpur

                '''
               
                try:
                   mailing.send_close_otp(row[0],'otp to close account',utext)
                   messagebox.showinfo('Account','otp has been sent to customer email')
                   attempt=1
                   while attempt<=3:
                        uotp=simpledialog.askstring('OTP','Enter OTP')
                        if str(otp)==uotp:
                            conobj=sqlite3.connect(database='bank.sqlite')
                            curobj=conobj.cursor()
                            query='delete from account where acno=?'
                            curobj.execute(query,(uacn,))
                            conobj.commit()
                            conobj.close()
                            messagebox.showinfo('closed','Account closed !')
                            break
                        else:
                            messagebox.showerror('close','invalid otp')
                            attempt+=1
                            if attempt==3:
                             messagebox.showerror('close','max attempts completed,you need to resend otp')
                except Exception as e:
                            print("Email sending error:", e) 
                            msg="Something went wrong,Kindly check internet connectivity or mail id"
                            messagebox.showerror('Account',msg)

                   
               
            
            lbl_title=Label(ifrm,text='This is close account screen',font=('arial',20,'bold'),bg='#ffffff',fg='red')
            lbl_title.pack()


            
            lbl_name=Label(ifrm,text='ACN',font=('arial',20,'bold'),bg='white')
            lbl_name.place(relx=.3,rely=.18)

            e_acn=Entry(ifrm,bd=5,font=('arial',20))
            e_acn.focus()
            e_acn.place(relx=.37,rely=.18)

            btn_otp=Button(ifrm,bd=5,font=('arial',15,'bold'),text='Send OTP',bg='powder blue',command=send_otp)
            btn_otp.place(relx=.68,rely=.18)

        def view():
            ifrm=Frame(frm,highlightbackground='black',highlightthickness=2)
            ifrm.place(relx=.15,rely=.19,relwidth=.7,relheight=.7)
            ifrm.configure(bg='white')

            def view_customer():
                uacn=e_acn.get()
                conobj=sqlite3.connect(database='bank.sqlite')
                curobj=conobj.cursor()
                query='select * from account where acno=?'
                curobj.execute(query,(uacn,))
                row=curobj.fetchone()
                if row==None:
                    messagebox.showerror('View','Record not found')
                else:
                    msg=f'''
               {'Name':10}==>{row[1]}
                {'Bal':10}==>{row[7]}
                {'Mob':10}==>{row[6]}
                {'Email':10}==>{row[5]}
                {'Open date':10}==>{row[10]}
                {'Adhar':10}==>{row[3]}
                    '''

                    messagebox.showinfo('View',msg)
                conobj.close()




            
            lbl_title=Label(ifrm,text='This is View account screen',font=('arial',20,'bold'),bg='#ffffff',fg='blue')
            lbl_title.pack()

             
            lbl_name=Label(ifrm,text='ACN',font=('arial',20,'bold'),bg='white')
            lbl_name.place(relx=.3,rely=.18)

            e_acn=Entry(ifrm,bd=5,font=('arial',20))
            e_acn.focus()
            e_acn.place(relx=.37,rely=.18)

            btn_otp=Button(ifrm,bd=5,font=('arial',15,'bold'),text='Send OTP',bg='powder blue',command=view_customer)
            btn_otp.place(relx=.68,rely=.18)

        
        lbl_wel=Label(frm,text='Welcome Admin',font=('arial',18,'bold'),bg='pink')
        lbl_wel.place(relx=0,rely=0)

        btn_logout=Button(frm,text='Logout',font=('arial',15,'bold'),command=logout,bg='powder blue')
        btn_logout.place(relx=.93,rely=0)
        
        
        btn_open=Button(frm,text='Open Account',font=('arial',18,'bold'),bg='green',fg='white',command=open)
        btn_open.place(relx=.25,rely=.1)

        btn_close=Button(frm,text='Close Account',font=('arial',18,'bold'),bg='red',fg='white',command=close)
        btn_close.place(relx=.45,rely=.1)

        btn_view=Button(frm,text='View Account',font=('arial',18,'bold'),bg='blue',fg='white',command=view)
        btn_view.place(relx=.65,rely=.1)

def main_frame():
    def refresh_captcha():
        nonlocal gen_captcha
        gen_captcha=generator.generate_captcha()
        lbl_captcha.config(text=gen_captcha)
    
    def call_fp_frame():
        frm.destroy()
        fp_frame()
    
    def login():
        uacn = e_acn.get()
        upass = e_pass.get()
        utype=cb_user.get()
        ucaptcha=e_captcha.get()

        if len(uacn)==0:
            messagebox.showerror('Login',"ACN can't be empty")
            return
        
        if len(upass)==0:
            messagebox.showerror('Login',"Pass can't be empty")
            return
        
        if ucaptcha!=gen_captcha.replace(' ',''):
            messagebox.showerror('Login','Inavlid captcha')
            return 

        if utype=='Admin' and uacn=='-1' and upass=='Admin':
            frm.destroy()
            admin_frame()

        elif utype=='Customer':
            conobj=sqlite3.connect(database='bank.sqlite')
            curobj=conobj.cursor()
            query='select * from account where acno=? and password=?'
            curobj.execute(query,(uacn,upass))
            tup=curobj.fetchone()
            conobj.close()
            if tup==None:
                messagebox.showerror('Login','Invalid ACN /Pass')
            else:
                frm.destroy()
                customer_frame(tup)
        else:
            messagebox.showerror('Login','Invalid user type')

    def reset_main_screen():
        e_acn.delete(0,'end')
        e_pass.delete(0,'end')
        e_captcha.delete(0,'end')
               

    frm=Frame(root,highlightbackground='black',highlightthickness=1.5)
    frm.configure(bg='pink')
    frm.place(relx=0,rely=.18,relwidth=1,relheight=.75)

    lbl_acn=Label(frm,text='🔑ACN',font=('arial',20,'bold'),bg='brown',fg='white')
    lbl_acn.place(relx=.3,rely=.1)

    e_acn=Entry(frm,font=('arial',20,'bold'),bd=5,fg='black')
    e_acn.place(relx=.4,rely=.1)
    e_acn.focus()

    lbl_pass=Label(frm,text='  Pass',font=('arial',20,'bold'),bg='brown',fg='white')
    lbl_pass.place(relx=.3,rely=.2)

    e_pass=Entry(frm,font=('arial',20,'bold'),bd=5,show='*',fg='black')
    e_pass.place(relx=.4,rely=.2)

    lbl_user=Label(frm,text='User Type',font=('arial',20,'bold'),bg='brown',fg='white')
    lbl_user.place(relx=.3,rely=.3)
    

    cb_user=Combobox(frm,values=['Customer','Admin'],font=('arial',20,'bold'))
    cb_user.current(0)
    cb_user.place(relx=.4,rely=.3)

    gen_captcha=generator.generate_captcha()
    lbl_captcha=Label(frm,text=gen_captcha,width=10,font=('Comic Sans MS',20,'bold'),bg='brown',fg='white')
    lbl_captcha.place(relx=.4,rely=.4)

    lbl_usercaptcha=Label(frm,text='Captcha',font=('arial',20,'bold'),bg='brown',fg='white')
    lbl_usercaptcha.place(relx=.3,rely=.5)

    
    e_captcha=Entry(frm,font=('arial',20,'bold'),bd=5,fg='black')
    e_captcha.place(relx=.4,rely=.5)

    btn_refresh=Button(frm,text='🔄refresh',font=('arial',15,'bold'),command=refresh_captcha,bg='powder blue')
    btn_refresh.place(relx=.53,rely=.4)

    btn_login=Button(frm,text='Login',font=('arial',15,'bold'),bd=5,width=10,command=login,bg='powder blue')
    btn_login.place(relx=.4,rely=.6)

    btn_reset=Button(frm,text='Reset',font=('arial',15,'bold'),bd=5,width=10,bg='powder blue',command=reset_main_screen)
    btn_reset.place(relx=.52,rely=.6)

    btn_fp=Button(frm,text='Forgot Password',font=('arial',15,'bold'),bd=5,width=20,command=call_fp_frame,bg='powder blue')
    btn_fp.place(relx=.42,rely=.7)


lbl_title=Label(root,text='Banking Automation',font=('arial',35,'bold','underline'),bg='powder blue')
lbl_title.pack()
lbl_dt=Label(root,text='',font=('arial',20,'bold'),bg='powder blue',fg='green')
lbl_dt.pack()

update_time() #function call

img=Image.open('logo1.jpg').resize((250,150))
img_pil=ImageTk.PhotoImage(img,master=root)
lbl_logo=Label(root,image=img_pil)
lbl_logo.place(x=0,y=0)
update_logo()

lbl_footer=Label(root,text='Developed by :priyanka yadav\n📞 9999999999',font=('arial',18,'bold'),bg='powder blue',fg='black')
lbl_footer.pack(side='bottom')

main_frame()


root.mainloop() #make root window visible 