import test from 'node:test';
import assert from 'node:assert/strict';
import { appOpenUrl } from '../browser-check.config.mjs';

test('the cache-buster and o55 switch stay in the query before a fragment', () => {
	const got = appOpenUrl('file:///tmp/page.html?x=1#frag', { stamp: 7, count: 2 });
	assert.equal(got, 'file:///tmp/page.html?x=1&cb=7-2&o55=off#frag');
	const u = new URL(got);
	assert.equal(u.searchParams.get('x'), '1');
	assert.equal(u.searchParams.get('cb'), '7-2');
	assert.equal(u.searchParams.get('o55'), 'off');
	assert.equal(u.hash, '#frag');
});

test('a fragment containing a question mark is still a fragment', () => {
	const got = appOpenUrl('http://127.0.0.1/page.html#frag?not-query', { stamp: 8, count: 3 });
	assert.equal(got, 'http://127.0.0.1/page.html?cb=8-3&o55=off#frag?not-query');
	assert.equal(new URL(got).hash, '#frag?not-query');
});

test('onboarding opens keep their explicit query and no forced o55 off', () => {
	const got = appOpenUrl('file:///tmp/page.html#frag', { onboarding: true, query: 'o55=fresh', stamp: 9, count: 4 });
	assert.equal(got, 'file:///tmp/page.html?cb=9-4&o55=fresh#frag');
	assert.equal(new URL(got).searchParams.get('o55'), 'fresh');
});

test('normal opens replace all inherited o55 values with off', () => {
	const page = 'file:///tmp/page.html?o55=fresh&x=1&%6F55=screen%3Dwelcome#frag';
	const got = new URL(appOpenUrl(page, { query: 'o55=fresh&x=2', stamp: 10 }));
	assert.deepEqual(got.searchParams.getAll('o55'), ['off']);
	assert.deepEqual(got.searchParams.getAll('x'), ['1', '2']);
	assert.equal(got.hash, '#frag');
});

test('an explicit onboarding query replaces the inherited o55 value', () => {
	const page = 'file:///tmp/page.html?o55=off&x=1#frag';
	const got = new URL(appOpenUrl(page, { onboarding: true, query: 'o55=screen=welcome' }));
	assert.deepEqual(got.searchParams.getAll('o55'), ['screen=welcome']);
	assert.equal(got.searchParams.get('x'), '1');
	assert.equal(got.hash, '#frag');
	const implicit = new URL(appOpenUrl(page, { onboarding: true }));
	assert.equal(implicit.searchParams.get('o55'), 'off');
});
