import { createHash } from 'node:crypto';
import { readFile } from 'node:fs/promises';

const manifest = JSON.parse(
	await readFile(new URL('../translation-manifest.json', import.meta.url), 'utf8'),
);
const apiUrl = 'https://api.github.com/repos/rust-lang/book/commits/main';
const headers = {
	Accept: 'application/vnd.github+json',
	'User-Agent': 'rust-book-ru-sync-check',
};

const commitResponse = await fetch(apiUrl, { headers });
if (!commitResponse.ok) {
	throw new Error(`GitHub API returned ${commitResponse.status} while checking upstream`);
}

const latestCommit = (await commitResponse.json()).sha;
const stalePages = [];

for (const [translation, entry] of Object.entries(manifest.pages)) {
	const sourceUrl = `https://raw.githubusercontent.com/rust-lang/book/${latestCommit}/src/${entry.source}`;
	const response = await fetch(sourceUrl, { headers });
	if (!response.ok) {
		throw new Error(`Could not download ${entry.source}: HTTP ${response.status}`);
	}
	const source = await response.text();
	const sha256 = createHash('sha256').update(source).digest('hex');
	if (sha256 !== entry.sha256) {
		stalePages.push({ translation, source: entry.source });
	}
}

console.log(`Tracked commit: ${manifest.sourceCommit}`);
console.log(`Latest commit:  ${latestCommit}`);

if (stalePages.length === 0) {
	console.log('All translated source files are current.');
	process.exit(0);
}

console.error('\nThe original changed for these translations:');
for (const page of stalePages) {
	console.error(`- ${page.translation} <- ${page.source}`);
}
process.exit(1);
