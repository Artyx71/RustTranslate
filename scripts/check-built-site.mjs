import { readdir, readFile, stat } from 'node:fs/promises';
import { extname, join, relative } from 'node:path';

const projectRoot = new URL('../', import.meta.url);
const distRoot = new URL('../dist/', import.meta.url);
const siteOrigin = 'https://artyx71.github.io';
const siteBase = '/RustTranslate';
const problems = [];
let htmlCount = 0;
let checkedLinks = 0;

async function walk(directory) {
	const entries = await readdir(directory, { withFileTypes: true });
	const files = [];
	for (const entry of entries) {
		const path = join(directory, entry.name);
		if (entry.isDirectory()) files.push(...(await walk(path)));
		else files.push(path);
	}
	return files;
}

function targetPath(pathname) {
	let relativePath = decodeURIComponent(pathname);
	if (relativePath === siteBase || relativePath === `${siteBase}/`) return 'index.html';
	if (relativePath.startsWith(`${siteBase}/`)) {
		relativePath = relativePath.slice(siteBase.length + 1);
	}
	if (relativePath === '404/') return '404.html';
	if (!relativePath || relativePath.endsWith('/')) return `${relativePath}index.html`;
	return extname(relativePath) ? relativePath : `${relativePath}/index.html`;
}

function idsIn(html) {
	return new Set(
		[...html.matchAll(/\s(?:id|name)="([^"]+)"/g)].map((match) =>
			decodeURIComponent(match[1]),
		),
	);
}

const distPath = distRoot.pathname;
const files = await walk(distPath);
const htmlByPath = new Map();
for (const file of files.filter((path) => path.endsWith('.html'))) {
	htmlByPath.set(relative(distPath, file), await readFile(file, 'utf8'));
}

for (const [file, html] of htmlByPath) {
	htmlCount += 1;
	const currentUrl = new URL(
		`${siteBase}/${file === 'index.html' ? '' : file.replace(/index\.html$/, '')}`,
		siteOrigin,
	);
	for (const match of html.matchAll(/\s(?:href|src)="([^"]+)"/g)) {
		const value = match[1];
		if (
			!value ||
			value.startsWith('data:') ||
			value.startsWith('mailto:') ||
			value.startsWith('javascript:')
		) {
			continue;
		}
		const targetUrl = new URL(value, currentUrl);
		if (targetUrl.origin !== siteOrigin) continue;
		checkedLinks += 1;
		const target = targetPath(targetUrl.pathname);
		const targetFile = join(distPath, target);
		try {
			if (!(await stat(targetFile)).isFile()) {
				problems.push(`${file}: ${value} -> missing ${target}`);
				continue;
			}
		} catch {
			problems.push(`${file}: ${value} -> missing ${target}`);
			continue;
		}

		if (targetUrl.hash && target.endsWith('.html')) {
			const targetHtml = htmlByPath.get(target) ?? (await readFile(targetFile, 'utf8'));
			const id = decodeURIComponent(targetUrl.hash.slice(1));
			if (!idsIn(targetHtml).has(id)) {
				problems.push(`${file}: ${value} -> missing anchor #${id}`);
			}
		}
	}
}

console.log(`Built HTML pages: ${htmlCount}`);
console.log(`Checked local links and assets: ${checkedLinks}`);

if (problems.length) {
	console.error(`Found ${problems.length} broken local references:`);
	for (const problem of problems.slice(0, 200)) console.error(`- ${problem}`);
	if (problems.length > 200) console.error(`- …and ${problems.length - 200} more`);
	process.exit(1);
}

console.log('All local routes, anchors, and assets resolve.');
