import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";

const read = (p) => readFileSync(new URL(`../${p}`, import.meta.url), "utf8");
const flavors = JSON.parse(read("flavors.json"));

test("the workflow builds exactly the apps in flavors.json", () => {
	const wf = read(".github/workflows/android.yml");
	const matrix = wf.match(/flavor: \[([^\]]+)\]/)[1].replace(/\s/g, "").split(",");
	assert.deepEqual(matrix.sort(), Object.keys(flavors).sort());
	assert.match(wf, /contents: write/);
});

test("every action in the workflow is pinned to a major version", () => {
	const uses = [...read(".github/workflows/android.yml").matchAll(/uses: ([\w./-]+)@(\S+)/g)];
	assert.ok(uses.length >= 5);
	for (const [, name, ref] of uses) assert.match(ref, /^v\d+/, `${name}@${ref}`);
});

test("the workflow paths match this repo's layout (project at the repo root)", () => {
	const wf = read(".github/workflows/android.yml");
	assert.doesNotMatch(wf, /working-directory: mobile/);
	assert.match(wf, /cache-dependency-path: package-lock\.json/);
	assert.match(wf, /working-directory: android/);
});

test("the README links every apk at this repo's latest release", () => {
	const readme = read("README.md");
	for (const f of Object.values(flavors)) {
		assert.ok(
			readme.includes(`tarekahmedabdelsabour-dev/ledgerx_mobile/releases/latest/download/${f.apkName}`),
			f.apkName,
		);
	}
});
