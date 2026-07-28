from flask import Flask, render_template, request, session, redirect
import random
import itertools
app = Flask(__name__)#Flaskアプリケーションを作成
app.secret_key = 'secret'#セッションを利用するための秘密鍵
@app.route('/')#topページ
def home():
    return render_template('home.html')
@app.route('/level')
def level():
    return render_template('level.html')
@app.route('/cpu_game/<level>')
def cpu_level(level):
    session.clear()
    session['level'] = level

    return redirect('/cpu_game')
@app.route('/cpu_game', methods = ['GET', 'POST'])#CPU対戦画面
def cpu_game():
    if 'memo' not in session:
        session['memo'] = [False] * 10
    message = ''
    message = f"難易度：{session.get('level', 'easy')}"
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
    if 'cpu_used' not in session:
        session['cpu_used'] = []
    if 'candidates' not in session:
        session['candidates'] = make_candidates()
    if request.method == 'POST':#フォーム送信の処理
        print("=== DEBUG ===")
        print("cpu_memory:", session.get('cpu_memory'))
        print("cpu_used:", session.get('cpu_used'))
        if session['player_ans'] is None:
            player_ans = request.form['player_ans']

            ok, result = check_number(player_ans)

            if not ok:
                return render_template(
                    'game.html',
                    message=result
                )

            session['memory'] = []
            session['player_ans'] = result
            
            return render_template(
                'game.html',
                message='CPUへの予想を入力してください。'
            )

        user = request.form['number']

        ok, result = check_number(user)

        if not ok:
            return render_template(
                'game.html',
                message=result
            )

        input_data = result

        session['user'] = user
        memory = session['memory']
        H, B = judge(ans, input_data)#playerのHit&Blow判定
        level = session.get('level', 'easy')

        if level == 'easy':
            cpu_guess = choice()

        elif level == 'normal':
            while True:
                    cpu_guess = choice()

                    if cpu_guess not in session['cpu_used']:
                        session['cpu_used'].append(cpu_guess)
                        session.modified = True
                        break
        elif level == 'hard':
            if not session['candidates']:
                session['candidates'] = make_candidates()
            is_first_move = len(session['cpu_memory']) == 0
            cpu_guess = base_guess(session['candidates'], first_move=is_first_move)
            session['cpu_used'].append(cpu_guess)
            session.modified = True
        elif level == 'expert':
            if not session['candidates']:
                session['candidates'] = make_candidates()
            is_first_move = len(session['cpu_memory']) == 0
            cpu_guess = best_guess_expert(session['candidates'], first_move=is_first_move)
            session['cpu_used'].append(cpu_guess)
            session.modified = True
        cpu_H, cpu_B = judge(session['player_ans'], cpu_guess)
        
        if level == 'hard':
            new_candidates = []

            for candidate in session['candidates']:
                h, b = judge(candidate, cpu_guess)

                if h == cpu_H and b == cpu_B:
                    new_candidates.append(candidate)

            session['candidates'] = new_candidates

        elif level == 'expert':
            new_candidates = []

            for candidate in session['candidates']:
                ok = True

                for history in session['cpu_memory']:
                    h, b = judge(candidate, history['guess'])

                    if h != history['H'] or b != history['B']:
                        ok = False
                        break

                if ok:
                    new_candidates.append(candidate)

            session['candidates'] = new_candidates
        session['cpu_memory'].append({
            'guess': cpu_guess,
            'display': ''.join(map(str, cpu_guess)),
            'H': cpu_H,
            'B': cpu_B
        })
        session.modified = True
        if H == 3:
            session.clear()
            return render_template(
                "result2.html",
                result="🎉 YOU WIN!! 🎉"
            )
        else:
            message = f'{H}Hit, {B}Blow'
        memory.append({
            'user' : user,
            'message': message
        })
        session['memory'] = memory
        if cpu_H == 3:
            session.clear()
            return render_template(
                "result2.html",
                result="🤖 YOU LOSE 🤖"
            )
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
        'player' : 'player2',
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
                if session['player1_finish']:
                    session.clear()
                    return render_template(
                        "result.html",
                        result="🤝 DROW！ 🤝"
                    )
                else:
                    session.clear()
                    return render_template(
                        "result.html",
                        result="🎉 Player2 WIN！ 🎉"
                    )
            else:
                if session['player1_finish']:
                    session.clear()
                    return render_template(
                        "result.html",
                        result="🎉 Player1 WIN！ 🎉"
                    )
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
def make_candidates():
    candidates = []

    for p in itertools.permutations(range(10), 3):
        candidates.append(list(p))

    return candidates
ALL_CANDIDATES = make_candidates()
def base_guess(candidates, first_move=False):
    if not candidates:
        return choice()

    # 初手はなるべく0Hit,0Blowになりやすい数字を優先
    if first_move:
        best_guess_val = None
        best_score = float("inf")

        for guess in ALL_CANDIDATES:
            if guess in session['cpu_used']:
                continue

            zero_count = 0
            for answer in candidates:
                h, b = judge(answer, guess)
                if h == 0 and b == 0:
                    zero_count += 1

            miss_score = len(candidates) - zero_count

            if miss_score < best_score:
                best_score = miss_score
                best_guess_val = guess

        return best_guess_val

    best_guess_val = None
    best_score = float("inf")

    for guess in ALL_CANDIDATES:
        if guess in session['cpu_used']:
            continue

        penalty = 0
        if session['cpu_memory']:
            last = session['cpu_memory'][-1]
            if last['H'] + last['B'] <= 1:
                overlap = sum(1 for n in guess if n in last['guess'])
                penalty = overlap * 1000

        groups = {}
        for answer in candidates:
            h, b = judge(answer, guess)
            key = (h, b)
            groups[key] = groups.get(key, 0) + 1

        worst_case = max(groups.values()) + penalty

        if (
            worst_case < best_score or
            (worst_case == best_score and guess in candidates)
        ):
            best_score = worst_case
            best_guess_val = guess

    return best_guess_val
def best_guess_expert(candidates, first_move=False):
    total = 0
    if session['cpu_memory']:
        last = session['cpu_memory'][-1]
        total = last['H'] + last['B']

    if total == 3:
        return _finalize_guess(last['guess'])

    tried_numbers = set()
    group_total = 0
    first_round_groups = []

    for history in session['cpu_memory']:
        guess_digits = set(history['guess'])
        h_b = history['H'] + history['B']

        if guess_digits.isdisjoint(tried_numbers):
            group_total += h_b
            first_round_groups.append({'digits': list(guess_digits), 'h_b': h_b})

        tried_numbers |= guess_digits

    untried_numbers = [n for n in range(10) if n not in tried_numbers]

    # 未試の数字が1個だけ残っていて、まだ合計3未満の場合 → 確定数字を使い、絞り込みに任せる
    if len(untried_numbers) == 1 and group_total < 3:
        confirmed_number = untried_numbers[0]
        return _narrow_guess(candidates, confirmed_numbers=[confirmed_number])

    if len(untried_numbers) == 1:
        confirmed_number = untried_numbers[0]

        for history in session['cpu_memory']:
            if confirmed_number in history['guess']:
                h_b = history['H'] + history['B']
                if h_b == 2:
                    pool = list(set(history['guess']) | {confirmed_number})
                    return _narrow_guess(candidates, confirmed_numbers=pool)

    if group_total >= 3:
        return _narrow_guess(candidates)

    # 未試の数字が3個以上残っている場合 → 使われていない組み合わせを探す
    if len(untried_numbers) >= 3:
        for c in itertools.combinations(untried_numbers, 3):
            for perm in itertools.permutations(c):
                guess_try = list(perm)
                if guess_try not in session['cpu_used']:
                    return guess_try

    return _narrow_guess(candidates)


def _finalize_guess(used_numbers):
    perms = [list(p) for p in itertools.permutations(used_numbers)]
    perms = [p for p in perms if p not in session['cpu_used']]

    if perms:
        valid_perms = []
        for p in perms:
            ok = True
            for history in session['cpu_memory']:
                h, b = judge(p, history['guess'])
                if h != history['H'] or b != history['B']:
                    ok = False
                    break
            if ok:
                valid_perms.append(p)

        if valid_perms:
            return valid_perms[0]
        return perms[0]

    return choice()


def _narrow_guess(candidates, confirmed_numbers=None):
    best_guess_val = None
    best_score = float("inf")

    for guess in ALL_CANDIDATES:
        if guess in session['cpu_used']:
            continue

        if confirmed_numbers:
            overlap = sum(1 for n in guess if n in confirmed_numbers)
            if overlap == 0:
                continue

        groups = {}
        for answer in candidates:
            h, b = judge(answer, guess)
            key = (h, b)
            groups[key] = groups.get(key, 0) + 1

        worst_case = max(groups.values())

        if worst_case < best_score:
            best_score = worst_case
            best_guess_val = guess

    if best_guess_val is not None:
        return best_guess_val

    if confirmed_numbers:
        return _narrow_guess(candidates, confirmed_numbers=None)

    return choice()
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
@app.route('/player_reset')
def player_reset():
    session.clear()      # セッションをリセット
    return redirect('/player')   # 二人対戦へ
@app.route('/game_reset')
def game_reset():
    session.clear()
    return redirect('/cpu_game')
@app.route('/home_reset')
def home_reset():
    session.clear()
    return redirect('/')
if __name__ == '__main__':#Flaskアプリを起動
    app.run()