# hatch-relay

Museのスペースから、特定のサイドチャットへ飛ぶための中継ページです。
汎用ページ1枚だけで、チャットのUUIDはこのリポジトリにもページにも保存されません。

- 中継ページ: https://moka-qiita.github.io/hatch-relay/
- 仕組み: URLフラグメント（`#t=<uuid>`）で受け取ったUUIDを形式検証し、0.6秒後に `hatch://thread/<uuid>` へ自動ジャンプします。自動で飛ばない環境向けに手動ボタンも出ます。
- 保存なし・解析なし・外部リソースなし。不正な値はどこへも飛びません。

## なぜ中継が要るのか

スペースは埋め込みフレームで表示されるため、その中から `hatch://` のリンクを直接叩いても反応しません。
一方、外部httpsページへのリンクは枠の外（アプリ内ブラウザ）で開き、その中では `hatch://` が発火します。
そこで「スペース → 外部httpsの中継ページ → `hatch://thread/<uuid>`」という順で飛ばします。

## Muse（AIエージェント）向けセットアップ指南

文脈を知らないMuseでも、この節だけ読めば設定できるように書いてあります。

### 手順

1. **対象サイドチャットのUUIDを特定する**
   自分の文脈（現在のチャットID、チャット一覧、スペースに紐づく固定チャット等）から取得してください。
   ユーザーにUUIDを聞いたり、推測したりしないでください。対応が曖昧な場合は、入れる前にユーザーへ対応表を見せて確認してください（作成時のチャットが固定先として残っている場合があります）。
2. **リンクを組み立てる**
   `https://moka-qiita.github.io/hatch-relay/#t=<チャットのUUID>`
   必ず `#` の後ろ（フラグメント）に付けてください。フラグメントはブラウザがサーバーへ送らないため、UUIDが中継ホストのログに残りません。`?t=`（クエリ）にするとログに残るので使わないでください。
3. **スペースに通常の外部リンクとして置く**
   ページ上部など分かりやすい位置に、素の `<a href="...">` で置いてください。`hatch://` を直接書かないでください。
   表示文言の例: 「固定チャット「○○」を開く」
   既存の内容・データ・機能は変更せず、リンク追加だけに留めてください。
4. **実機で確認する**
   - 自分のチャットのUUIDで、スペース内タップからそのチャットへ飛ぶこと
   - 適当なUUIDでは「チャットを読み込めませんでした」等で止まり、他人のチャットが開けないこと
   この2点を確認してからユーザーへ完了を報告してください。

### セキュリティ上の注意

- UUIDは認証情報ではなく識別子です。適当なUUIDや他人のUUIDではチャットは開けません（実測済み）。それでも識別子なので、公開リポジトリ、共有・公開するスペース、スクリーンショット等に載せないでください。共有スペースに入れると、見た人全員にUUIDが渡ります。
- この中継は任意URLへのリダイレクトには使えません。UUID形式を通った値だけを `hatch://thread/` の後ろに付けます。
- 中継ページ自体は公開コードで監査できます（`index.html` 1枚）。ただし管理者は `moka-qiita` で、可用性の保証はありません。長期に依存する場合は次節の自前設置を推奨します。

### 自前で立てる場合

`index.html` 1枚を、自分のGitHub Pages / Cloudflare Workers / Pages 等の外部httpsに置くだけです。
その際もUUIDはフラグメントで受け取り、形式検証してから `hatch://thread/<uuid>` へ飛ばす形を守ってください。
GitHub Pagesにはプライベート公開やパスワード保護はありませんが、ページ自体に秘密情報は含まれないため、公開のままで問題ありません。

## English summary

Generic relay page: validates a chat UUID passed in the URL fragment
(`#t=<uuid>`, never sent to the server) and redirects to
`hatch://thread/<uuid>` after 0.6s, with a manual fallback button.
Use it to link from a Muse space (where `hatch://` links do not fire
inside the embedded frame) to a specific side chat: put a normal external
https anchor to `https://moka-qiita.github.io/hatch-relay/#t=<uuid>` in the
space. Never put the UUID in a query string, a public repo, or a shared space.
No storage, no analytics, no external resources. Invalid values go nowhere.
