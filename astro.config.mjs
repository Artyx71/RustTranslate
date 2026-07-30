// @ts-check
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import { bookSidebar } from './src/data/book-navigation.mjs';

// https://astro.build/config
export default defineConfig({
	site: 'https://artyx71.github.io',
	base: '/RustTranslate',
	integrations: [
		starlight({
			title: 'Rust: русское издание',
			description:
				'Актуальный перевод The Rust Programming Language с пояснениями и отслеживанием изменений оригинала.',
			logo: {
				src: './src/assets/rust-mark.svg',
				alt: 'Логотип Rust: русское издание',
			},
			favicon: '/favicon.svg',
			locales: {
				root: { label: 'Русский', lang: 'ru' },
			},
			lastUpdated: true,
			credits: false,
			editLink: {
				baseUrl: 'https://github.com/Artyx71/RustTranslate/edit/main/',
			},
			social: [
				{
					icon: 'github',
					label: 'Исходный код на GitHub',
					href: 'https://github.com/Artyx71/RustTranslate',
				},
			],
			customCss: ['./src/styles/custom.css'],
			components: {
				Footer: './src/components/BookFooter.astro',
			},
			sidebar: [
				{ label: 'О проекте', link: '/' },
				...bookSidebar,
				{
					label: 'Перевод',
					items: [
						{ label: 'Статус и качество', slug: 'translation-status' },
						{
							label: 'Английский оригинал',
							link: 'https://doc.rust-lang.org/book/',
							attrs: { target: '_blank', rel: 'noopener' },
						},
					],
				},
			],
		}),
	],
});
