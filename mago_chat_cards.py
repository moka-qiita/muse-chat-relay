#!/usr/bin/env python3
"""孫チャット分岐のリンクカードHTMLと引き継ぎ文を決定論的に生成する。

カードの見た目・文言のブレをなくすための正。エージェントは出力をそのまま使い、
HTMLを手書きしない。

使い方:
  # ブランチ元に残すカード（孫チャットへ）
  python3 mago_chat_cards.py forward --title "年始の初詣プラン" \
      --desc "1月2日の朝に近所の神社へ。" --chat-id <孫チャットのUUID>

  # 孫チャット側に置くカード（ブランチ元へ戻る）
  python3 mago_chat_cards.py return --parent-title "AIエージェントを考える会" \
      --chat-id <ブランチ元のUUID>

  # 孫チャットへ送る引き継ぎ文（returnカードのHTML込み）
  python3 mago_chat_cards.py handoff --title "年始の初詣プラン" \
      --context "引き継ぐ文脈をここに" \
      --parent-title "AIエージェントを考える会" --parent-id <ブランチ元のUUID>
"""
import argparse
import html
import re
import sys

DEFAULT_RELAY = "https://moka-qiita.github.io/muse-chat-relay/#t="
UUID_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$"
)

# 実機ダークモードのカード（左に方向アイコン円、太字タイトル＋灰色サブ、右にシェブロン、
# カード全体がタップ領域）に合わせたレイアウト。色はテーマ変数でライト／ダーク両対応。
CARD_STYLE = (
    "box-sizing:border-box;display:flex;align-items:center;gap:14px;"
    "font-family:inherit;color:var(--hatch-widget-text);"
    "background:var(--hatch-widget-surface);border:1px solid var(--hatch-widget-border);"
    "border-radius:20px;padding:16px 18px;max-width:100%;text-decoration:none"
)
ICON_STYLE = (
    "flex:0 0 auto;width:44px;height:44px;border-radius:50%;"
    "background:var(--hatch-widget-surface-muted);color:var(--hatch-widget-accent);"
    "display:flex;align-items:center;justify-content:center"
)
BODY_STYLE = "flex:1 1 auto;min-width:0"
TITLE_STYLE = "font-size:17px;font-weight:700;line-height:1.35"
SUB_STYLE = (
    "font-size:14px;color:var(--hatch-widget-muted);line-height:1.4;margin-top:2px"
)
CHEVRON_STYLE = "flex:0 0 auto;color:var(--hatch-widget-accent);display:flex"


def _arrow(direction: str) -> str:
    path = "M5 12h13M13 6l6 6-6 6" if direction == "right" else "M19 12H6M11 6l-6 6 6 6"
    return (
        '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="2.2" stroke-linecap="round" '
        f'stroke-linejoin="round"><path d="{path}"/></svg>'
    )


def _chevron() -> str:
    return (
        '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="2.2" stroke-linecap="round" '
        'stroke-linejoin="round"><path d="M9 5l7 7-7 7"/></svg>'
    )


def _card(title: str, sub: str, direction: str, chat_id: str, relay: str) -> str:
    return (
        f'<a href="{relay}{chat_id}" style="{CARD_STYLE}">\n'
        f'<span style="{ICON_STYLE}">{_arrow(direction)}</span>\n'
        f'<span style="{BODY_STYLE}">'
        f'<span style="{TITLE_STYLE}">{html.escape(title)}</span><br>'
        f'<span style="{SUB_STYLE}">{html.escape(sub)}</span></span>\n'
        f'<span style="{CHEVRON_STYLE}">{_chevron()}</span>\n'
        f"</a>"
    )


def check_uuid(value: str) -> str:
    if not UUID_RE.match(value):
        sys.exit(f"UUIDの形式が不正です: {value}")
    return value


def forward_card(title: str, desc: str, chat_id: str, relay: str) -> str:
    return _card(title, desc, "right", chat_id, relay)


def return_card(parent_title: str, chat_id: str, relay: str) -> str:
    return _card("ブランチ元に戻る", parent_title, "left", chat_id, relay)


def handoff(title: str, context: str, parent_title: str, parent_id: str, relay: str) -> str:
    card = return_card(parent_title, parent_id, relay)
    return (
        f"これは孫チャット「{title}」です。ブランチ元は「{parent_title}」です。\n\n"
        f"引き継ぐ文脈:\n{context}\n\n"
        "このチャットで最初にやること:\n"
        "1. 次のHTMLを一字一句そのまま widget.create_html_widget に渡して"
        "「ブランチ元に戻る」カードを提示する（手書き・改変しない）。\n"
        f"---\n{card}\n---\n"
        "2. カードと一緒に、引き継いだ文脈の要点を短く伝える。\n"
        "3. 外部送信・予約・登録は、本人の明示的な承認なしにしない。"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("forward")
    p.add_argument("--title", required=True)
    p.add_argument("--desc", required=True)
    p.add_argument("--chat-id", required=True)

    p = sub.add_parser("return")
    p.add_argument("--parent-title", required=True)
    p.add_argument("--chat-id", required=True)

    p = sub.add_parser("handoff")
    p.add_argument("--title", required=True)
    p.add_argument("--context", required=True)
    p.add_argument("--parent-title", required=True)
    p.add_argument("--parent-id", required=True)

    for sub_parser in parser._subparsers._group_actions[0].choices.values():
        sub_parser.add_argument(
            "--relay",
            default=DEFAULT_RELAY,
            help="中継URL（#t= まで）。自前の中継を使う場合に差し替える",
        )

    args = parser.parse_args()
    if args.cmd == "forward":
        print(forward_card(args.title, args.desc, check_uuid(args.chat_id), args.relay))
    elif args.cmd == "return":
        print(return_card(args.parent_title, check_uuid(args.chat_id), args.relay))
    else:
        print(
            handoff(
                args.title,
                args.context,
                args.parent_title,
                check_uuid(args.parent_id),
                args.relay,
            )
        )


if __name__ == "__main__":
    main()
