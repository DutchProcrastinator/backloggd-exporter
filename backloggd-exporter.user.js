// ==UserScript==
// @name         Backloggd - Export Backlog
// @namespace    https://github.com/DutchProcrastinator/backloggd-exporter
// @version      0.2.2
// @icon         https://www.google.com/s2/favicons?sz=64&domain=backloggd.com
// @license      GPL-3.0-or-later
// @description  Adds buttons to your Backloggd backlog, played and games pages that save your backlog or played games to a JSON file.
// @match        https://backloggd.com/*
// @match        https://www.backloggd.com/*
// @grant        none
// @noframes
// @updateURL    https://raw.githubusercontent.com/DutchProcrastinator/backloggd-exporter/main/backloggd-exporter.user.js
// @downloadURL  https://raw.githubusercontent.com/DutchProcrastinator/backloggd-exporter/main/backloggd-exporter.user.js
// ==/UserScript==

(function () {
    'use strict';

    const DELAY_MS = 1500; // pause between pages
    const MAX_PAGES = 200; // safety stop
    const BOX_ID = 'tm-backloggd-export';
    const KINDS = {
        backlog: { label: 'Export backlog', path: 'backlog/' },
        played: { label: 'Export played', path: 'played/' },
    };
    const PLAYED_STATUSES = ['Played', 'Completed', 'Retired', 'Shelved', 'Abandoned'];
    // #user_games is the current container, the other one is from before Backloggd 1.18.
    // [game_id] leaves out the empty placeholder cards.
    const CARDS = ['#user_games', '#user-games-library-container']
        .map((box) => `${box} .card.game-cover[game_id]`)
        .join(', ');

    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

    /** The user whose backlog, played or games page this is, or null on any other page. */
    function pageUser() {
        const found = location.pathname.match(/^\/u\/([^/]+)\/(?:backlog|played|games)(?:\/|$)/);
        return found ? decodeURIComponent(found[1]) : null;
    }

    /** The rating from 1 to 10 (half stars), or null if unrated. */
    function ratingOf(card) {
        // The stars can sit next to the card, inside the same wrapper.
        const box = card.closest('.rating-hover') ?? card;
        const holder = card.matches('[data-rating]') ? card : box.querySelector('[data-rating]');
        const given = Number(holder?.getAttribute('data-rating'));
        if (given > 0) return given;
        const width = box.querySelector('.stars-top')?.getAttribute('style')?.match(/width:\s*([\d.]+)%/);
        return width && Number(width[1]) > 0 ? Math.round(Number(width[1]) / 10) : null;
    }

    /** Completed, Shelved and so on, or null if the page does not say. */
    function statusOf(card) {
        const box = card.closest('.rating-hover') ?? card;
        const holder = card.matches('[data-status-title]')
            ? card
            : box.querySelector('[data-status-title]');
        const title = holder?.getAttribute('data-status-title')?.trim();
        return PLAYED_STATUSES.includes(title) ? title : null;
    }

    function parsePage(doc) {
        const games = [...doc.querySelectorAll(CARDS)].map((card) => {
            const href = card.querySelector('a[href*="/games/"]')?.getAttribute('href') ?? '';
            return {
                id: Number(card.getAttribute('game_id')),
                name:
                    card.querySelector('.game-text-centered')?.textContent.trim() ||
                    card.querySelector('img.card-img')?.getAttribute('alt')?.trim() ||
                    '',
                slug: href.match(/\/games\/([^/?#]+)/)?.[1] ?? '',
                rating: ratingOf(card),
                status: statusOf(card),
            };
        });
        let total = null;
        for (const el of doc.querySelectorAll('.subtitle-text')) {
            const found = el.textContent.match(/([\d,]+)\s+games?\b/i);
            if (found) {
                total = Number(found[1].replace(/,/g, ''));
                break;
            }
        }
        return { games, total };
    }

    async function fetchPage(user, kind, page) {
        const url = `/u/${encodeURIComponent(user)}/${KINDS[kind].path}?page=${page}`;
        const reply = await fetch(url, { credentials: 'same-origin' });
        if (!reply.ok) throw new Error(`page ${page} gave HTTP ${reply.status}`);
        const doc = new DOMParser().parseFromString(await reply.text(), 'text/html');
        // The site's bot check. It is never worked around: the user's own browser passes it on reload.
        if (doc.querySelector('#anubis_challenge')) {
            throw new Error('Backloggd wants to check your browser. Reload this page, then try again');
        }
        return parsePage(doc);
    }

    /** Read pages until the stated total is reached, or a page brings nothing new. */
    async function collect(user, kind, onProgress) {
        const found = new Map();
        let total = null;
        for (let page = 1; page <= MAX_PAGES; page++) {
            if (page > 1) await sleep(DELAY_MS);
            const result = await fetchPage(user, kind, page);
            total = total ?? result.total;
            const before = found.size;
            for (const game of result.games) found.set(game.id, game);
            onProgress(found.size, total);
            if (found.size === before) break; // past the end: empty, or the last page again
            if (total !== null && found.size >= total) break;
        }
        return { games: [...found.values()], total };
    }

    function download(name, data) {
        const link = document.createElement('a');
        link.href = URL.createObjectURL(
            new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' }),
        );
        link.download = name;
        document.body.append(link);
        link.click();
        link.remove();
        setTimeout(() => URL.revokeObjectURL(link.href), 10000);
    }

    async function run(button, kind) {
        const user = pageUser();
        if (!user) return;
        // One export at a time, so the site never gets two streams of requests.
        const buttons = document.querySelectorAll(`#${BOX_ID} button`);
        for (const b of buttons) b.disabled = true;
        try {
            const { games, total } = await collect(user, kind, (n, of) => {
                button.textContent = `Reading… ${n}${of === null ? '' : ` of ${of}`}`;
            });
            if (!games.length) throw new Error('No games found');
            const exportedAt = new Date().toISOString();
            download(`backloggd-${kind}-${user}-${exportedAt.slice(0, 10)}.json`, {
                format: 1,
                kind,
                user,
                exportedAt,
                total,
                games,
            });
            const short = total !== null && games.length < total;
            button.textContent = short
                ? `Saved only ${games.length} of ${total} games`
                : `Saved ${games.length} games`;
        } catch (error) {
            console.error('[backloggd-exporter]', error);
            button.textContent = KINDS[kind].label;
            alert(`Export stopped: ${error.message}.`);
        } finally {
            for (const b of buttons) b.disabled = false;
        }
    }

    function showButtons() {
        const existing = document.getElementById(BOX_ID);
        if (!pageUser()) {
            existing?.remove();
            return;
        }
        if (existing) return;
        const box = document.createElement('div');
        box.id = BOX_ID;
        box.style.cssText =
            'position:fixed;right:16px;bottom:16px;z-index:9999;display:flex;gap:8px';
        for (const [kind, { label }] of Object.entries(KINDS)) {
            const button = document.createElement('button');
            button.type = 'button';
            button.dataset.kind = kind;
            button.textContent = label;
            button.style.cssText =
                'padding:10px 16px;border:0;border-radius:6px;background:#ea377a;color:#fff;' +
                'font:600 14px sans-serif;cursor:pointer';
            button.addEventListener('click', () => run(button, kind));
            box.append(button);
        }
        document.body.append(box);
    }

    showButtons();
    document.addEventListener('turbo:load', showButtons); // the site swaps pages without reloading
})();
