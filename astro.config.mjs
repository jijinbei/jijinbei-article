import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';
import remarkLinkCard from './src/plugins/remark-link-card.mjs';
import remarkMermaid from './src/plugins/remark-mermaid.mjs';

export default defineConfig({
  site: 'https://article.jijinbei.jp',
  integrations: [sitemap()],
  markdown: {
    remarkPlugins: [remarkMath, remarkLinkCard, remarkMermaid],
    rehypePlugins: [rehypeKatex],
    remarkRehype: {
      footnoteLabel: '脚注',
      footnoteLabelTagName: 'h2',
      footnoteBackLabel: (i) => `本文の参照 ${i + 1} に戻る`,
    },
    shikiConfig: { themes: { light: 'github-light', dark: 'github-dark' } },
  },
});
