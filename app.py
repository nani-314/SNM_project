from flask import Flask, render_template, request, redirect, url_for,flash, session, send_file
from otp import genotp
from cmail import send_mail
from stoken import entoken,dntoken
import mysql.connector
from io import BytesIO
import flask_excel as excel
import re
mydb=mysql.connector.connect(user='root',host='localhost',password='M@//e$h1405',database='snm_db')
app=Flask(__name__)
app.secret_key='M@//e$h1405'
excel.init_excel(app)
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/userregister',methods=['GET','POST'])
def userregister():
    if request.method=='POST':
        print(request.form)
        username=request.form['username']
        useremail=request.form['email']
        password=request.form['password']
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select count(user_email) from users where user_email=%s',[useremail])
        email_count=cursor.fetchone()
        if email_count[0]==0:
            gotp=genotp()
            userdata={'useremail':useremail,'username':username,'password':password,'gotp':gotp}
            subject='OTP for SNM Application'
            body=f'Use the given OTP {gotp}'
            send_mail(to=useremail,body=body,subject=subject)
            flash(f'OTP has been sent to {useremail}')
            return redirect(url_for('otpverify',endata=entoken(data=userdata)))
        elif email_count[0]==1:
            flash(f'{useremail} already existed please login')
            return redirect(url_for('userregister'))
        else:
            flash('Oops')
    return render_template('register.html')

@app.route('/otpverify/<endata>',methods=['GET','POST'])
def otpverify(endata):
    if request.method=='POST':
        user_otp=request.form['otp']
        dndata=dntoken(data=endata)
        if dndata['gotp']==user_otp:
            cursor=mydb.cursor()
            cursor.execute('insert into users(username,user_email,password) values(%s,%s,%s)',[dndata['username'],dndata['useremail'],dndata['password']])
            mydb.commit()
            cursor.close()
            flash(f'Details registered successfully')
            return redirect(url_for('userlogin'))
        else:
            flash('Invalid OTP')
    return render_template('otp.html')

@app.route('/userlogin',methods=['GET','POST'])
def userlogin():
    if not session.get('user'):
        if request.method=='POST':
            login_usermail=request.form['email']
            login_password=request.form['password']
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select count(*) from users where user_email=%s',[login_usermail])
            email_count=cursor.fetchone()
            if email_count[0]==1:
                cursor.execute('select password from users where user_email=%s',[login_usermail])
                stored_password=cursor.fetchone()
                if stored_password[0]==login_password:
                    session['user']=login_usermail
                    return redirect(url_for('dashboard'))
                else:
                    flash('password was incorrect')
                    return redirect(url_for('userlogin'))
            elif email_count[0]==0:
                flash(f'{login_usermail} not found')
                return redirect(url_for('userlogin'))
        return render_template('login.html')
    else:
        return redirect(url_for('dashboard'))

@app.route('/dashboard')
def dashboard():
    if session.get('user'):
        return render_template('dashboard.html')
    else:
        flash('please login first')
        return redirect(url_for('userlogin'))

# @app.route('/addnotes',methods=['POST'])
# def addnotes():
#     if session.get('user'):
#         if request.method=='POST':
#             title=request.form['note-title']
#             description=request.form['note-description']
#             cursor=mydb.cursor(buffered=True)
#             cursor.execute('select user_id from users where user_email=%s', [session.get('user')])
#             user_id=cursor.fetchone()
#             if user_id:
#                 cursor.execute('insert into notes(Title, Description, added_by) values(%s,%s,%s)', [title, description, user_id[0]])
#                 mydb.commit()
#                 flash('notes add successfully')
#                 return redirect(url_for('dashboard'))
#             else:
#                 flash('user id not found')
#                 return redirect(url_for('addnotes'))
#         else:
#             flash('could not store data')
#             return redirect(url_for('dashboard'))
#     else:
#         flash('please login first to add notes')
#         return redirect(url_for('userlogin'))

@app.route('/addnotes', methods=['GET', 'POST'])
def addnotes():
    if not session.get('user'):
        flash('please login first to add notes')
        return redirect(url_for('userlogin'))
    if request.method == 'POST':
        title = request.form['note-title']
        description = request.form['note-description']
        cursor = mydb.cursor(buffered=True)
        cursor.execute('select user_id from users where user_email=%s', [session.get('user')])
        user_id = cursor.fetchone()
        if user_id:
            cursor.execute(
                'insert into notes(Title, Description, added_by) values(%s, %s, %s)',
                [title, description, user_id[0]]
            )
            mydb.commit()
            flash('Note added successfully')
            return redirect(url_for('dashboard'))
        else:
            flash('User ID not found')
            return redirect(url_for('addnotes'))
    return render_template('addnotes.html')



# @app.route('/viewallnotes')
# def viewallnotes():
#     if session.get('user'):
#         cursor=mydb.cursor(buffered=True)
#         cursor.execute('select * from notes where added_by=(select user_id from users where user_email=%s)', [session.get('user')])
#         all_notesdata=cursor.fetchall()
#         if all_notesdata:
#             return render_template('dashboard.html', all_notesdata=all_notesdata)
#         else:
#             flash('Could not fetch notes data')
#             return redirect(url_for('dashboard'))
#     else:
#         flash ('please login to view all notes')
#         return redirect(url_for('dashboard'))

@app.route('/viewallnotes')
def viewallnotes():
    if session.get('user'):
        cursor = mydb.cursor(buffered=True)
        cursor.execute(
            'select * from notes where added_by=(select user_id from users where user_email=%s)',
            [session.get('user')]
        )
        all_notesdata = cursor.fetchall()
        return render_template('viewallnotes.html', all_notesdata=all_notesdata)
    else:
        flash('please login to view all notes')
        return redirect(url_for('userlogin'))


@app.route('/viewnotes/<nid>')
def viewnotes(nid):
    if session.get('user'):
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select * from notes where notes_id=%s',[nid])
        notes_data=cursor.fetchone()
        if notes_data:
            return render_template('viewnotes.html',notes_data=notes_data)
        else:
            flash('could not fetch notes data')
            return redirect(url_for('viewallnotes'))
    else:
        flash('please login to view notes')
        return redirect(url_for('userlogin'))
    
@app.route('/deletenotes/<nid>')
def deletenotes(nid):
    if session.get('user'):
        cursor=mydb.cursor(buffered=True) 
        cursor.execute('select user_id from users where user_email=%s',[session.get('user')])
        user_id=cursor.fetchone()
        cursor.execute('delete from notes where notes_id=%s and added_by=%s',[nid,user_id[0]])
        mydb.commit()
        flash('notes deleted successfully')
        return redirect(url_for('viewallnotes'))
    else:
        flash('to delete notes pls login first')           
        return redirect(url_for('userlogin'))

@app.route('/updatenotes/<nid>',methods=['GET','POST'])
def updatenotes(nid):
    if session.get('user'):
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select * from notes where notes_id=%s',[nid])
        notes_data=cursor.fetchone()
        if request.method=='POST':
            updated_title=request.form['title']
            updated_description=request.form['description']
            cursor=mydb.cursor(buffered=True)
            cursor.execute('update notes set Title=%s,Description=%s where notes_id=%s',[updated_title,updated_description,nid])
            mydb.commit()
            flash('notes updated successfully')
            return redirect(url_for('viewnotes',nid=nid))
        return render_template('updatenotes.html',notes_data=notes_data)
    else:
        flash('to update notes pls login first')
        return redirect(url_for('userlogin'))

@app.route('/uploadfile', methods=['GET','POST'])
def uploadfile():
    if session.get('user'):
        if request.method=='POST':
            file_data=request.files['file-upload']
            filename=file_data.filename
            f_data=file_data.read()
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select user_id from users where user_email=%s',[session.get('user')])
            user_id=cursor.fetchone()
            cursor.execute('insert into filesdata(file_name,file_data,added_by) values(%s,%s,%s)',[filename,f_data,user_id[0]])
            mydb.commit()
            cursor.close()
            flash('file added successfully')
            return redirect(url_for('dashboard'))
        return render_template('uploadfile.html')
    else:
        flash('please Login to upload file')
        return redirect(url_for('userlogin'))

# @app.route('/viewallfiles')
# def viewallfiles():
#     if session.get('user'):
#         cursor=mydb.cursor(buffered=True)
#         cursor.execute('select * from filesdata where added_by=(select user_id from users where user_email=%s)', [session.get('user')])
#         all_filesdata=cursor.fetchall()
#         if all_filesdata:
#             return render_template('dashboard.html', all_filesdata=all_filesdata)
#         else:
#             flash('Could not fetch file data')
#             return redirect(url_for('dashboard'))
#     else:
#         flash ('please login to view all notes')
#         return redirect(url_for('dashboard'))

@app.route('/viewallfiles')
def viewallfiles():
    if session.get('user'):
        cursor = mydb.cursor(buffered=True)
        cursor.execute(
            'select * from filesdata where added_by=(select user_id from users where user_email=%s)',
            [session.get('user')]
        )
        all_filesdata = cursor.fetchall()
        return render_template('viewallfiles.html', all_filesdata=all_filesdata)
    else:
        flash('please login to view all files')
        return redirect(url_for('userlogin'))

@app.route('/deletefiles/<fid>')
def deletefiles(fid):
    if session.get('user'):
        cursor=mydb.cursor(buffered=True) 
        cursor.execute('select user_id from users where user_email=%s',[session.get('user')])
        user_id=cursor.fetchone()
        cursor.execute('delete from filesdata where file_id=%s and added_by=%s',[fid,user_id[0]])
        mydb.commit()
        flash('files deleted successfully')
        return redirect(url_for('viewallfiles'))
    else:
        flash('to delete notes pls login first')           
        return redirect(url_for('userlogin'))

@app.route('/viewfile/<fid>')
def viewfile(fid):
    if session.get('user'):
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select file_id,file_name,file_data,created_at from filesdata where file_id=%s and added_by=(select user_id from users where user_email=%s)',[fid,session.get('user')])
        filedata=cursor.fetchone()
        bytes_array=BytesIO(filedata[2])
        return send_file(bytes_array,download_name=filedata[1], as_attachment=False)
    else:
        flash('please login to view file')
        return redirect(url_for('userlogin'))

@app.route('/downloadfile/<fid>')
def downloadfile(fid):
    if session.get('user'):
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select file_id,file_name,file_data,created_at from filesdata where file_id=%s and added_by=(select user_id from users where user_email=%s)',[fid,session.get('user')])
        filedata=cursor.fetchone()
        bytes_array=BytesIO(filedata[2])
        return send_file(bytes_array,download_name=filedata[1], as_attachment=True)
    else:
        flash('please login to view file')
        return redirect(url_for('userlogin'))

@app.route('/getexceldata')
def getexceldata():
    if session.get('user'):
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select user_id from users where user_email=%s',[session.get('user')])
        user_id=cursor.fetchone()
        cursor.execute('select * from notes where added_by=%s',[user_id[0]])
        notes_data=cursor.fetchall()
        data=[list(i) for i in notes_data]
        columns_heading=['NoteID','Title','Description','Notes_created_time']
        data.insert(0,columns_heading)
        return excel.make_response_from_array(data,'xlsx',file_name='data')
    else:
        flash('Please login first to get excel data')
        return redirect(url_for('userlogin'))

@app.route('/search',methods=['POST'])
def search():
    if session.get('user'):
        if request.method=='POST':
            searchdata=request.form['sdata']
            strng=['A-Za-z0-9']
            pattern=re.compile(f'^{strng}',re.IGNORECASE)
            if re.match(pattern,searchdata):
                cursor=mydb.cursor(buffered=True)
                cursor.execute('select * from notes where Title like %s or Description like %s or created_at like %s or notes_id like %s',[searchdata+'%',searchdata+'%',searchdata+'%',searchdata+'%'])
                search_result=cursor.fetchall()
                cursor.execute('select * from filesdata where file_name like %s or created_at like %s',[searchdata+'%',searchdata+'%'])
                search_result2=cursor.fetchall()
                if search_result or search_result2:
                    return render_template('dashboard.html',search_result=search_result,search_result2=search_result2)
                else:
                    flash('no search result found')
                    return redirect(url_for('dashboard'))
            else:
                flash('enter details')
                return redirect(url_for('dashboard'))
    else:
        flash('Please login first to search')
        return redirect(url_for('userlogin'))

@app.route('/userlogout')
def userlogout():
    if session.get('user'):
        session.pop('user')
        return redirect(url_for('userlogin'))
    else:
        flash('To logout you must login')
        return redirect(url_for('userlogin'))
app.run(use_reloader=True,debug=True)