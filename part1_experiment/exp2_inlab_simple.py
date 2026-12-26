#!/usr/bin/python3
# -*- coding: utf-8 -*-

# 実験2（実験室版）: 絵画から感じる感情と、絵画の好みを調べる
#
# 流れ: 参加者情報の入力 → 同意 → 課題1 感情語の比較 → 課題2 好み / 課題3 感情（順番は order で決まる）→ アンケート
# 結果: data_simple/ に、課題ごとの CSV を保存する（test モードは data_simple_test/）
# 終了: 課題の途中で Esc キーを押すと、そこまでのデータを残して終わる

import csv
import os
from psychopy import gui, visual, event, core
import random
import sys
import time
import pandas as pd

# このスクリプトがあるフォルダを基準に、ファイルを読み書きする
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# ---------- 参加者情報 ----------
sub_info = {'mode': ['formal', 'test'], 'subNum': '', 'gender': ['female', 'male', 'other'],
            'age': '', 'color_vision': ['normal', 'not normal'],
            'pattern': ['1', '2'], 'order': ['1', '2']}

inputDlg = gui.DlgFromDict(dictionary=sub_info, title='exp2 (emotion and liking)',
                           order=['mode', 'subNum', 'gender', 'age', 'color_vision', 'pattern', 'order'],
                           tip={'mode': 'test = 3 words, 6 demo paintings',
                                'pattern': 'painting set (formal only)',
                                'order': '1 = liking first, 2 = emotion first'})

# OK なら続け、キャンセルなら終了する
if inputDlg.OK:
    print(sub_info)
else:
    print('user cancelled')
    sys.exit()

# ---------- 刺激リストの読み込み ----------
# 絵のリスト、感情語の組、4 つの質問文、感情語
df_art = pd.read_csv('stimuli/pattern' + sub_info['pattern'] + '.csv')
df_pair = pd.read_csv('stimuli/word_pairings.csv')
block_list = list(pd.read_csv('stimuli/task_conditions.csv')['task_instruction'])
word_list = list(pd.read_csv('stimuli/emotion_word.csv')['emo_word'])

# 保存先。test モードでは、公開できる絵 6 枚（demo.csv）と、感情語 3 つだけを使う
data_path = 'data_simple/'
if sub_info['mode'] == 'test':
    data_path = 'data_simple_test/'
    df_art = pd.read_csv('stimuli/demo.csv')
    word_list = word_list[:3]
    df_pair = df_pair[df_pair['word1'].isin(word_list) & df_pair['word2'].isin(word_list)]

art_num = len(df_art)
# 比較する 2 語の組のリスト
pair_list = df_pair[['word1', 'word2']].values.tolist()

# ---------- 結果ファイル（課題ごとに 1 つ） ----------
if not os.path.exists(data_path):
    os.mkdir(data_path)
# ファイル名の後半（日時、参加者番号、条件）
file_end = '_{}_{}_pattern_{}_order_{}.csv'.format(time.strftime('%Y%m%d_%H%M%S'), sub_info['subNum'],
                                                   sub_info['pattern'], sub_info['order'])
# 全ての行の先頭に付ける、参加者情報の列名と値
sub_title = ['SubjectNumber', 'Gender', 'Age', 'ColorVision', 'Pattern', 'Order']
sub_data = [sub_info['subNum'], sub_info['gender'], sub_info['age'], sub_info['color_vision'],
            sub_info['pattern'], sub_info['order']]

# 課題1: 感情語の比較
word_file = open(data_path + 'word' + file_end, 'w', encoding='utf-8-sig', newline='')
word_writer = csv.writer(word_file)
word_writer.writerow(sub_title + ['Block', 'Instruction', 'Trial', 'Left_Word', 'Right_Word', 'Resp_Word', 'Rt'])

# 課題2: 好み
like_file = open(data_path + 'like' + file_end, 'w', encoding='utf-8-sig', newline='')
like_writer = csv.writer(like_file)
like_writer.writerow(sub_title + ['Trial', 'Art_ID', 'Resp_Like', 'Rt'])

# 課題3: 感情
emo_file = open(data_path + 'emotion' + file_end, 'w', encoding='utf-8-sig', newline='')
emo_writer = csv.writer(emo_file)
emo_writer.writerow(sub_title + ['Trial', 'Art_ID', 'Emo_Word', 'Resp_Emo', 'Rt'])

# ---------- 画面 ----------
# 全画面で表示する。大きさの単位は画面の高さ（絵の大きさもこの単位で書かれている）
win = visual.Window(size=[1920, 1080], color='#808080', fullscr=True, units='height')
myMouse = event.Mouse(visible=False)
rt_clock = core.Clock()
font = 'Meiryo'


def quit_exp():
    """ファイルと画面を閉じて、実験を終了する。"""
    word_file.close()
    like_file.close()
    emo_file.close()
    win.close()
    core.quit()


# ---------- 同意書と課題の説明文 ----------
text_consent = visual.TextStim(win, font=font, height=0.03, wrapWidth=1.4, pos=(0, 0.08), text=(
    '課題への参加同意書\n\n'
    'この課題は絵画の感情判断と選好判断についての研究です。\n\n'
    '（1）課題の内容について理解しました。\n'
    '（2）この課題の測定結果は学術研究の目的のみ利用されます。\n'
    '（3）参加者は自分の意思でこの課題に参加します。\n'
    '（4）この課題は安全であり、健康への影響はありません。\n\n'
    '内容に同意した上で参加する場合は、「同意する」を押してください。'))

instr_word = ('【感情語比較課題】\n\n画面に二つの感情単語が出てきます。\n\n'
              '画面の中央に指示された内容に従って、左右の矢印キーを使って答えてください。\n\n'
              'この課題は４ブロックあります。毎回指示が変わりますので、ご注意ください。\n\n'
              'スペースキーを押して次へ進んでください。')
instr_like = ('【美的評価課題】\n\n' + str(art_num) + '枚の絵画が順番に画面に呈示されます。\n\n'
              '呈示された絵画がどれくらい好きかについて、5段階で評価してください。\n'
              '回答はマウスを使って、対応する番号をクリックしてください。\n\n'
              '1. 全く好きではない\n2. あまり好きではない\n3. どちらとも言えない\n4. やや好き\n5. 非常に好き\n\n'
              '課題を理解したら、スペースキーを押して始めてください。')
instr_emo = ('【感情評価課題】\n\n' + str(art_num) + '枚の絵画が順番に画面に呈示されます。\n'
             '絵画の下には「感情語」が出ます。\n\n'
             '呈示された絵画からこの感情を感じたら、左矢印キー（Yes）を押してください\n\n'
             '呈示された絵画からこの感情を感じなかったら、右矢印キー（No）を押してください\n\n'
             '課題を理解したら、スペースキーを押して始めてください。')

# ---------- 画面に出すボタンと文字 ----------
# 同意ボタン
button = visual.ShapeStim(win, lineColor=None, fillColor='white',
                          vertices=[[0.12, 0.04], [-0.12, 0.04], [-0.12, -0.04], [0.12, -0.04]],
                          pos=(0, -0.38))
text_button = visual.TextStim(win, text='同意する', font=font, height=0.03, color='black', pos=(0, -0.38))

# 説明文と、進み具合（例: 3/50）
text_instr = visual.TextStim(win, text='', font=font, height=0.035, wrapWidth=1.5)
text_count = visual.TextStim(win, text='', font=font, height=0.04, pos=(0, 0.45))

# 課題1: 質問と、左右の感情語
text_question = visual.TextStim(win, text='', font=font, height=0.05, wrapWidth=1.5, pos=(0, 0.2))
text_left = visual.TextStim(win, text='', font=font, height=0.06, color='black', pos=(-0.3, 0))
text_right = visual.TextStim(win, text='', font=font, height=0.06, color='black', pos=(0.3, 0))

# 課題3: 感情語と、Yes / No の案内
text_emo = visual.TextStim(win, text='', font=font, height=0.05, pos=(0, -0.4))
text_yes = visual.TextStim(win, text='Yes\n左キー', font=font, height=0.03, pos=(-0.3, -0.4))
text_no = visual.TextStim(win, text='No\n右キー', font=font, height=0.03, pos=(0.3, -0.4))

# 課題2: 評価の両端の説明
text_low = visual.TextStim(win, text='全く好きではない', font=font, height=0.03, pos=(-0.45, -0.37))
text_high = visual.TextStim(win, text='非常に好き', font=font, height=0.03, pos=(0.42, -0.37))


def show_text(text):
    """説明文を表示し、スペースキーが押されるまで待つ。"""
    text_instr.text = text
    text_instr.draw()
    win.flip()
    keys = event.waitKeys(keyList=['space', 'escape'])
    if 'escape' in keys:
        quit_exp()


def wait_left_right():
    """画面を表示して左右のキーを待ち、押されたキーと反応時間を返す。"""
    # 前に押されたキーを消してから待つ
    event.clearEvents()
    win.callOnFlip(rt_clock.reset)  # 画面が出た瞬間から反応時間を測る
    win.flip()
    key, rt = event.waitKeys(keyList=['left', 'right', 'escape'], timeStamped=rt_clock)[0]
    if key == 'escape':
        quit_exp()
    return key, rt


# ---------- 課題1: 2 つの感情語のうち、質問に当てはまる方を選ぶ ----------
def word_task():
    show_text(instr_word)
    # 4 つの質問（より複雑、より単純など）の順番を混ぜる
    random.shuffle(block_list)

    # 4 ブロックくり返す。ブロックごとに質問が変わる
    for block in range(4):
        text_question.text = block_list[block]
        show_text(block_list[block] + '\n\nスペースキーを押して始めてください。')
        random.shuffle(pair_list)

        for trial in range(len(pair_list)):
            # 左右のどちらに出すかを、無作為に決める
            left_word, right_word = random.sample(pair_list[trial], 2)
            text_left.text = left_word
            text_right.text = right_word

            # 画面に出して、左右のキーを待つ
            text_question.draw()
            text_left.draw()
            text_right.draw()
            key, rt = wait_left_right()

            # 押したキーを、選んだ感情語に直す
            if key == 'left':
                resp_word = left_word
            else:
                resp_word = right_word

            # 1 試行ごとに 1 行書き、すぐに保存する
            word_writer.writerow(sub_data + [block + 1, block_list[block], trial + 1,
                                             left_word, right_word, resp_word, rt])
            word_file.flush()

        show_text('終了です\nスペースキーを押して次へ')


# ---------- 課題2: 絵画がどれくらい好きか（1〜5） ----------
def like_task():
    show_text(instr_like)
    # 絵の順番を混ぜる
    art_list = list(range(art_num))
    random.shuffle(art_list)

    # 1〜5 の評価ボタン
    scale = visual.Slider(win, ticks=(1, 2, 3, 4, 5), labels=('1', '2', '3', '4', '5'), granularity=1,
                          style='radio', pos=(0, -0.37), size=(0.5, 0.05), labelHeight=0.04,
                          font=font, markerColor='red', lineColor='white')

    for trial in range(art_num):
        # 今回の絵を読み込む
        art = df_art.iloc[art_list[trial]]
        Target_Art = visual.ImageStim(win, image='stimuli/' + art['Art_Path'], size=(art['width_norm'], art['height_norm']))
        text_count.text = str(trial + 1) + '/' + str(art_num)

        # 前の回答を消し、マウスを表示する
        scale.reset()
        win.setMouseVisible(True)
        win.callOnFlip(rt_clock.reset)
        # 1〜5 のどれかがクリックされるまで、絵を表示し続ける
        while scale.getRating() is None:
            if event.getKeys(keyList=['escape']):
                quit_exp()
            Target_Art.draw()
            text_count.draw()
            text_low.draw()
            text_high.draw()
            scale.draw()
            win.flip()

        # 1 試行ごとに 1 行書き、すぐに保存する
        like_writer.writerow(sub_data + [trial + 1, art['Art_ID'], int(scale.getRating()), rt_clock.getTime()])
        like_file.flush()

    win.setMouseVisible(False)


# ---------- 課題3: 絵画からその感情を感じるか（左 = Yes、右 = No） ----------
def emo_task():
    show_text(instr_emo)
    # 絵の順番を混ぜる
    art_list = list(range(art_num))
    random.shuffle(art_list)

    for trial in range(art_num):
        # 今回の絵を読み込む
        art = df_art.iloc[art_list[trial]]
        Target_Art = visual.ImageStim(win, image='stimuli/' + art['Art_Path'], size=(art['width_norm'], art['height_norm']))
        text_count.text = str(trial + 1) + '/' + str(art_num)
        # 感情語の順番も、絵ごとに混ぜる
        random.shuffle(word_list)

        # 同じ絵に対して、感情語を 1 つずつ聞く
        for word in word_list:
            text_emo.text = word
            Target_Art.draw()
            text_count.draw()
            text_emo.draw()
            text_yes.draw()
            text_no.draw()
            key, rt = wait_left_right()

            # 左キー = Yes（1）、右キー = No（0）
            if key == 'left':
                resp_emo = 1  # Yes
            else:
                resp_emo = 0  # No

            # 1 回答ごとに 1 行書き、すぐに保存する
            emo_writer.writerow(sub_data + [trial + 1, art['Art_ID'], word, resp_emo, rt])
            emo_file.flush()


# ---------- アンケート（ボタンをクリックして答える） ----------
# アンケートの項目: 芸術様式と、アートへの関心
art_style = ['キュビズム', 'モダニズム', 'アブストラクト', 'アール・ヌーヴォー', 'シュルレアリスム', 'ポスト印象派',
             'ラファエル前派', 'ポストモダン', '表現主義', '印象派', 'ダダイズム']
art_interest = ['学校の美術の授業は楽しかった',
                'アートについて人と話すのは楽しい',
                'アートに興味のある友人や知人が自分には多い',
                '私はアートに興味がある',
                '私は新たな芸術的な感動や体験をいつも探している',
                '自分を魅了するような美術品の存在に日常生活の中で自然に気づく',
                'アートに興味のある家庭に生まれた']


def make_button(text, pos, width):
    """白いボタンと、その上の文字を作る。"""
    box = visual.Rect(win, width=width, height=0.05, pos=pos, lineColor=None, fillColor='white')
    label = visual.TextStim(win, text=text, font=font, height=0.022, color='black', pos=pos)
    return box, label


def click_page(texts, buttons, is_done):
    """buttons の中でクリックされたものを返す。is_done() が True なら「次へ」も押せる。"""
    next_box, next_label = make_button('次へ', (0, -0.42), 0.2)
    while True:
        if event.getKeys(keyList=['escape']):
            quit_exp()
        for stim in texts:
            stim.draw()
        for box, label in buttons:
            box.draw()
            label.draw()
        # 全部答えるまで、「次へ」は灰色のまま
        next_box.fillColor = 'white' if is_done() else '#999999'
        next_box.draw()
        next_label.draw()
        win.flip()

        if myMouse.getPressed()[0]:
            # 1 回のクリックを 2 回と数えないように、ボタンを離すまで待つ
            clicked = [n for n, (box, label) in enumerate(buttons) if box.contains(myMouse)]
            go_next = next_box.contains(myMouse)
            while myMouse.getPressed()[0]:
                core.wait(0.01)
            if clicked:
                return clicked[0]
            if go_next and is_done():
                return 'next'


def question_task():
    """アンケートを行い、結果を 1 行にまとめて保存する。"""
    win.setMouseVisible(True)

    # 質問1: 知っている芸術様式（いくつでも選べる。もう一度押すと取り消し）
    title = visual.TextStim(win, font=font, height=0.03, wrapWidth=1.6, pos=(0, 0.35),
                            text='次の芸術様式について、少しでも知っているものを全て選んでください。\n（一つもなければ、そのまま「次へ」）')
    style_buttons = [make_button(art_style[i], (-0.45 + 0.3 * (i % 4), 0.15 - 0.1 * (i // 4)), 0.27)
                     for i in range(len(art_style))]
    style_resp = [0] * len(art_style)
    while True:
        i = click_page([title], style_buttons, lambda: True)
        if i == 'next':
            break
        style_resp[i] = 1 - style_resp[i]
        style_buttons[i][0].fillColor = 'red' if style_resp[i] == 1 else 'white'

    # 質問2: アートへの関心（1〜7 から 1 つ選ぶ）
    texts = [visual.TextStim(win, font=font, height=0.03, wrapWidth=1.6, pos=(0, 0.4),
                             text='次の文は、あなたにどれくらい当てはまりますか。\n1 = まったく当てはまらない、7 = 非常によく当てはまる')]
    interest_buttons = []
    for q in range(len(art_interest)):
        y = 0.27 - 0.09 * q
        texts.append(visual.TextStim(win, text=art_interest[q], font=font, height=0.024, wrapWidth=0.9,
                                     pos=(-0.78, y), anchorHoriz='left', alignText='left'))
        for value in range(1, 8):
            interest_buttons.append(make_button(str(value), (0.25 + 0.075 * (value - 1), y), 0.05))
    interest_resp = [0] * len(art_interest)  # 0 = まだ答えていない
    while True:
        i = click_page(texts, interest_buttons, lambda: 0 not in interest_resp)
        if i == 'next':
            break
        # 何番目の文の、何番のボタンか
        q = i // 7
        interest_resp[q] = i % 7 + 1
        for n in range(7):
            interest_buttons[q * 7 + n][0].fillColor = 'red' if n == i % 7 else 'white'

    win.setMouseVisible(False)
    with open(data_path + 'question' + file_end, 'w', encoding='utf-8-sig', newline='') as question_file:
        question_writer = csv.writer(question_file)
        question_writer.writerow(sub_title + art_style + art_interest)
        question_writer.writerow(sub_data + style_resp + interest_resp)


# ---------- ここから実験の本番 ----------
# 同意画面
win.setMouseVisible(True)
# 「同意する」が押されるまで待つ。マウスが重なるとボタンが赤くなる
while not myMouse.isPressedIn(button):
    if button.contains(myMouse):
        button.fillColor = 'red'
    else:
        button.fillColor = 'white'
    if event.getKeys(keyList=['escape']):
        quit_exp()
    text_consent.draw()
    button.draw()
    text_button.draw()
    win.flip()
win.setMouseVisible(False)

# 課題1 → 課題2・3
word_task()

# order 1 = 好みが先、order 2 = 感情が先
if sub_info['order'] == '1':
    like_task()
    emo_task()
else:
    emo_task()
    like_task()

show_text('課題は終了です。\n\n最後に、簡単なアンケートがあります。\nスペースキーを押して次へ進んでください。')

question_task()
show_text('実験は終了です。お疲れ様でした。\n\nスペースキーを押すと終了します。')

# データファイルと画面を閉じる
word_file.close()
like_file.close()
emo_file.close()
win.close()
print('Succeed!')
core.quit()
