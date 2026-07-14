from flask import Flask, render_template, request, session, redirect
import random
app = Flask(__name__)#Flaskアプリケーションを作成
app.secret_key = 'secret'#セッションを利用するための秘密鍵
@app.route('/')#topページ
def home():
    return render_template('home.html')
@app.route('/cpu_game', methods = ['GET', 'POST'])#CPU対戦画面
def cpu_game():
    message = ''
    H = 0
    B = 0
    if 'ans' not in session:#CPUの秘密の数字作成
        session['ans'] = choice()
    ans = session['ans']
    if 'memory' not in session:#playerの予想履歴を保存
        session['memory'] = []
    memory = session['memory']
    user = ''
    if 'player_ans' not in session:#playerの秘密の数字を保存
        session['player_ans'] = None
    
    if 'cpu_memory' not in session:#CPUの予想履歴を保存
        session['cpu_memory'] = []

    if request.method == 'POST':#フォーム送信の処理
        if session['player_ans'] is None:#playerの秘密の数字を入力
            session['memory'] = []
            session['player_ans'] = [int(i) for i in request.form['player_ans']]
        user = request.form['number']#playerの数字の入力
        input_data = request.form['number']
        session['user'] = user
        memory = session['memory']
        input_data = [int(i) for i in input_data]#文字列を整数のリストへ変換
        H, B = judge(ans, input_data)#playerのHit&Blow判定
        cpu_guess = choice()#CPUの数字選択

        cpu_H, cpu_B = judge(session['player_ans'], cpu_guess)
    
        session['cpu_memory'].append({
            'guess': ''.join(map(str, cpu_guess)),
            'result': f'{cpu_H}Hit {cpu_B}Blow'
        })
        if H == 3:
            session.pop('ans')
            session['player_ans'] = None
            message = "🎉 YOU WIN!! 🎉"
        else:
            message = f'{H}Hit, {B}Blow'
        memory.append({
            'user' : user,
            'message': message
        })
        session['memory'] = memory
        if cpu_H == 3:
            message = 'CPUの勝ち'
    return render_template('game.html', message = message,)
@app.route('/player', methods = ['GET', 'POST'])
def player_game():
    message = ''
    if 'player1_ans' not in session:#player1の秘密の数字を保存
        session['player1_ans'] = None
    if 'player2_ans' not in session:#player2の秘密の数字を保存
        session['player2_ans'] = None
    if 'turn' not in session:
        session['turn'] = 1
    if 'memory' not in session:#playerの予想履歴を保存
        session['memory'] = []
    if 'player1_finish' not in session:
        session['player1_finish'] = False
    memory = session['memory']
    if request.method == 'POST':#フォーム送信の処理
        if session['player1_ans'] is None:#player1の秘密の数字を入力
            player1_ans = request.form['player1_ans']

            ok, result = check_number(player1_ans)

            if not ok:
                return render_template(
                    'player.html',
                    message=result
                )

            session['player1_ans'] = result

            return render_template(
                'player.html',
                message='player2の秘密の数字を入力してください'
            )
        if session['player2_ans'] is None:#player2の秘密の数字を入力
            player2_ans = request.form['player2_ans']

            ok, result = check_number(player2_ans)

            if not ok:
                return render_template(
                    'player.html',
                    message=result
                )

            session['player2_ans'] = result

            return render_template(
                'player.html',
                message='player1のターンです'
            )
            
        user = request.form['number']

        ok, result = check_number(user)

        if not ok:
            return render_template(
                'player.html',
                message=result
            )

        input_data = result
        if session['turn'] == 1:#player1のターン
            H, B = judge(session['player2_ans'], input_data)#player2のHit&Blow判定
            memory.append({
            'player' : 'player1',
            'user' : user,
            'message': f'{H}Hit, {B}Blow'
            })
            if H == 3:
                session['player1_finish'] = True
                session['turn'] = 2
                message = 'Player2の最後のターンです'
            else:
                session['turn'] = 2
                message = 'player2のターン'
        else:
            H, B = judge(session['player1_ans'], input_data)#player1のHit&Blow判定
            memory.append({
            'player' : 'player2',
            'user' : user,
            'message': f'{H}Hit, {B}Blow'
            })
            if H == 3:
                message = "🎉 BINGO!! 🎉"
                session.clear()
            else:
                if session['player1_finish']:
                    message = "🎉 BINGO!! 🎉"
                    session.clear()
                else:
                    session['turn'] = 1
                    message = 'player1のターン'
        session['memory'] = memory
    return render_template('player.html',
        message = message)
def check_number(number):
    if len(number) != 3:
        return False, "3桁の数字を入力してください。"

    if len(set(number)) != 3:
        return False, "同じ数字は使えません。3桁すべて違う数字を入力してください。"

    try:
        number = [int(i) for i in number]
    except ValueError:
        return False, "数字のみ入力してください。"

    return True, number
@app.route('/reset')
def reset():
    session.clear()
    return redirect('/')
def choice():
        choices = list(range(0,10))
        random.shuffle(choices)
        return choices[:3]

def judge(ans, input_data):#Hit&Blowの判定
    
    H = 0
    for a, i in zip(ans, input_data):
        if a == i:
            H = H+1
    B = 0
    for i in input_data:
        if i in ans:
            B = B+1 
    B = B - H
    return H, B
if __name__ == '__main__':#Flaskアプリを起動
    app.run()