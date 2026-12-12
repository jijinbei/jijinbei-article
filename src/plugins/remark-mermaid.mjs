// ```mermaid のコードブロックを <pre class="mermaid"> にする。
// 図はブラウザで public/vendor/mermaid.min.js が描く（記事ページのスクリプトが、図があるときだけ読み込む）。
const esc = (s) => s.replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));

function walk(node) {
  for (const [i, c] of (node.children ?? []).entries()) {
    if (c.type === 'code' && c.lang === 'mermaid') {
      node.children[i] = { type: 'html', value: `<pre class="mermaid">${esc(c.value)}</pre>` };
    } else walk(c);
  }
}

export default function remarkMermaid() {
  return (tree) => walk(tree);
}
