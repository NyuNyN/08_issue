from flask import Flask, request, render_template
import random # ランダムデータ作成のためのライブラリ
from datetime import datetime

app = Flask(__name__)

# 1. プロジェクトのトップ（じゃんけんアプリや、課題のアプリへのリンクを配置するだけ）
@app.route('/')
def index():
    return render_template('index.html')

# 2. じゃんけんアプリの入力フォーム
@app.route('/janken')
def janken():
    # じゃんけんの入力画面のテンプレートを呼び出し
    return render_template('janken_form.html')

# 3. じゃんけんデータ送信先とじゃんけん結果表示画面
@app.route('/janken/play', methods=["POST"])
def janken_play():
    # <input type="text" id="your_name" name="name">
    name = request.form.get("name")
    if not name:
        name = "名無しさん"
    hand = request.form.get("hand", None)

    # <input type="checkbox" id="is_settai" name="settai">
    # チェックありのときは "on" が送られ、チェックなしのときはキー自体が送られない（None）
    is_settai = request.form.get("settai") is not None

    if is_settai:
        # 接待モード：後出しでもグーを出したことにする
        if hand is None:
            hand = "rock"
        # プレイヤーの手に必ず負ける手をCPUに出させる
        lose_hand = {"rock": "scissor", "scissor": "paper", "paper": "rock"}
        cpu = lose_hand[hand]
    else:
        # リストの中からランダムに選ぶ
        cpu = random.choice(["rock", "scissor", "paper"])

    # プレイヤーが勝ったかどうか（結果メッセージを赤くするために使う）
    is_win = False

    # じゃんけん処理
    if hand == cpu:
        result_message = "あいこ"
    else:
        if hand == "rock":
            if cpu == "scissor":
                result_message = "{}の勝ち".format(name)
                is_win = True
            else:
                result_message = "{}の負け".format(name)
        elif hand == "scissor":
            if cpu == "paper":
                result_message = "{}の勝ち".format(name)
                is_win = True
            else:
                result_message = "{}の負け".format(name)
        elif hand == "paper":
            if cpu == "rock":
                result_message = "{}の勝ち".format(name)
                is_win = True
            else:
                result_message = "{}の負け".format(name)
        else:
            result_message = "後出しはダメです。"

    # 渡したいデータを先に定義しておいてもいいし、テンプレートを先に作っておいてもいい
    return render_template('janken_play.html',
                           result_message=result_message,
                           name=name,
                           hand=hand,
                           cpu=cpu,
                           is_win=is_win)

# 4. 占いアプリの入力フォーム
@app.route('/uranai')
def uranai():
    return render_template('uranai_form.html')

# 占い結果（1〜5）ごとのタイトルとメッセージ
URANAI_MESSAGES = {
    5: ("大吉", "最高の運勢です！思い切って新しいことに挑戦しましょう！"),
    4: ("中吉", "良い流れが来ているようです。周りの人への感謝を忘れずに。"),
    3: ("小吉", "ささやかな幸せが見つかる日。いつもと違う道を、歩いてみては？"),
    2: ("末吉", "焦らず一歩ずつ。準備をしておけば後で運が開けると信じてます。"),
    1: ("凶", "今日は無理をせず、ゆっくり休むのが吉です。恐み恐み。"),
}

# 5. 占いデータ送信先と占い結果表示画面
@app.route('/uranai/play', methods=["POST"])
def uranai_play():
    # 空白だけの入力も未入力として扱うため、前後の空白を除去する
    name = request.form.get("name", "").strip()
    birthday_str = request.form.get("birthday", "").strip()

    is_error = False
    birth_date = None

    # 入力チェック（名前・生年月日が未入力、または日付に変換できない場合は入力不備）
    if not name or not birthday_str:
        is_error = True
    else:
        try:
            birth_date = datetime.strptime(birthday_str, "%Y-%m-%d")
        except ValueError:
            is_error = True

    if is_error:
        uranai_rank = 1
        title = "不備"
        message = "入力不備で占えませんでした"
    else:
        # 現在日付と生年月日を yyyyMMdd 形式の整数にする
        today_int = int(datetime.now().strftime("%Y%m%d"))
        birth_int = int(birth_date.strftime("%Y%m%d"))

        # 占いの計算
        results_table = [5, 1, 3, 2, 4]
        diff = abs(today_int - birth_int)
        index = (diff * len(name)) % 5
        uranai_rank = results_table[index]  # 1〜5の数値が入る

        title, message = URANAI_MESSAGES[uranai_rank]

    return render_template('uranai_play.html',
                           name=name,
                           birthday=birth_date.strftime("%Y年%m月%d日") if birth_date else "",
                           uranai_rank=uranai_rank,
                           title=title,
                           message=message,
                           is_error=is_error)


if __name__ == '__main__':
    # portは適宜書き換えてください
    app.run(host="10.1.21.56", port=8888, debug=True)
