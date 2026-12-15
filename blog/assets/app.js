/* brew-bro 블로그 — 빌드 없이 도는 정적 렌더러 */
(function () {
  'use strict';

  var CATS = [
    { id: 'all', label: '전체' },
    { id: 'it-ai', label: 'IT·AI' },
    { id: 'life', label: '알뜰·생활 꿀팁' },
    { id: 'homecafe', label: '홈카페 레시피' }
  ];

  var app = document.getElementById('app');
  var posts = [];
  var state = { cat: 'all', q: '' };
  var cache = {};

  function catLabel(id) {
    for (var i = 0; i < CATS.length; i++) if (CATS[i].id === id) return CATS[i].label;
    return id;
  }

  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  /* ---------- 마크다운(일부) → HTML ---------- */

  function inline(text) {
    var keep = [];
    function slot(html) { keep.push(html); return '\u0000' + (keep.length - 1) + '\u0000'; }

    var s = esc(text);

    // 코드 스팬
    s = s.replace(/`([^`]+)`/g, function (m, code) {
      return slot('<code>' + code + '</code>');
    });
    // 링크 [글](주소)
    s = s.replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+|[^\s)]+)\)/g, function (m, label, href) {
      return slot('<a href="' + href + '" target="_blank" rel="noopener noreferrer">' + label + '</a>');
    });
    // 굵게
    s = s.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
    // 기울임
    s = s.replace(/(^|[\s(])\*([^*\s][^*]*)\*/g, '$1<em>$2</em>');
    // 맨 주소 자동 링크
    s = s.replace(/(^|[\s(])(https?:\/\/[^\s<)\u0000]+)/g, function (m, pre, url) {
      return pre + slot('<a href="' + url + '" target="_blank" rel="noopener noreferrer">' + url + '</a>');
    });

    s = s.replace(/\u0000(\d+)\u0000/g, function (m, i) { return keep[Number(i)]; });
    return s;
  }

  var RE = {
    h2: /^##\s+(.*)$/,
    h3: /^###\s+(.*)$/,
    hr: /^\s*(---|\*\*\*|___)\s*$/,
    ul: /^\s*([-*·])\s+(.*)$/,
    ol: /^\s*(\d+)[.)]\s+(.*)$/,
    quote: /^\s*>\s?(.*)$/,
    img: /^!\[([^\]]*)\]\((\S+?)(?:\s+"([^"]*)")?\)$/,
    tableRow: /^\s*\|(.+)\|\s*$/,
    tableSep: /^\s*\|?[\s:|-]*\|[\s:|-]*$/
  };

  function mdToHtml(src) {
    var lines = String(src).replace(/\r\n?/g, '\n').split('\n');
    var out = [];
    var i = 0;

    function flushParagraph(buf) {
      if (buf.length) {
        out.push('<p>' + inline(buf.join(' ')) + '</p>');
        buf.length = 0;
      }
    }

    var para = [];

    while (i < lines.length) {
      var line = lines[i];

      if (!line.trim()) { flushParagraph(para); i++; continue; }

      var m;

      if ((m = line.match(RE.h2))) { flushParagraph(para); out.push('<h2>' + inline(m[1].trim()) + '</h2>'); i++; continue; }
      if ((m = line.match(RE.h3))) { flushParagraph(para); out.push('<h3>' + inline(m[1].trim()) + '</h3>'); i++; continue; }
      if (RE.hr.test(line)) { flushParagraph(para); out.push('<hr>'); i++; continue; }

      if ((m = line.match(RE.img))) {
        flushParagraph(para);
        var cap = m[3] ? '<figcaption>' + inline(m[3]) + '</figcaption>' : '';
        out.push('<figure><img src="' + esc(m[2]) + '" alt="' + esc(m[1]) + '" loading="lazy">' + cap + '</figure>');
        i++; continue;
      }

      if ((m = line.match(RE.quote))) {
        flushParagraph(para);
        var qbuf = [];
        while (i < lines.length && (m = lines[i].match(RE.quote))) { qbuf.push(m[1]); i++; }
        out.push('<blockquote>' + inline(qbuf.join(' ')) + '</blockquote>');
        continue;
      }

      // 표
      if (RE.tableRow.test(line) && i + 1 < lines.length && RE.tableSep.test(lines[i + 1]) && lines[i + 1].indexOf('-') !== -1) {
        flushParagraph(para);
        var cells = function (row) {
          return row.trim().replace(/^\|/, '').replace(/\|$/, '').split('|').map(function (c) { return c.trim(); });
        };
        var head = cells(line);
        i += 2;
        var body = [];
        while (i < lines.length && RE.tableRow.test(lines[i])) { body.push(cells(lines[i])); i++; }
        var html = '<div class="table-wrap"><table><thead><tr>';
        html += head.map(function (c) { return '<th>' + inline(c) + '</th>'; }).join('');
        html += '</tr></thead><tbody>';
        body.forEach(function (row) {
          html += '<tr>' + row.map(function (c) { return '<td>' + inline(c) + '</td>'; }).join('') + '</tr>';
        });
        html += '</tbody></table></div>';
        out.push(html);
        continue;
      }

      // 목록
      if (RE.ul.test(line) || RE.ol.test(line)) {
        flushParagraph(para);
        var ordered = RE.ol.test(line);
        var items = [];
        while (i < lines.length) {
          var mm = lines[i].match(RE.ul) || lines[i].match(RE.ol);
          if (!mm) break;
          items.push('<li>' + inline(mm[2].trim()) + '</li>');
          i++;
        }
        out.push(ordered ? '<ol>' + items.join('') + '</ol>' : '<ul>' + items.join('') + '</ul>');
        continue;
      }

      para.push(line.trim());
      i++;
    }
    flushParagraph(para);
    return out.join('\n');
  }

  /* ---------- 목록 뷰 ---------- */

  function filtered() {
    var q = state.q.trim().toLowerCase();
    return posts.filter(function (p) {
      if (state.cat !== 'all' && p.cat !== state.cat) return false;
      if (!q) return true;
      var hay = [p.title, p.excerpt, catLabel(p.cat), (p.tags || []).join(' ')].join(' ').toLowerCase();
      return hay.indexOf(q) !== -1;
    });
  }

  function cardHtml(p) {
    var cover = p.cover
      ? '<a class="card-cover" href="#/p/' + encodeURIComponent(p.slug) + '"><img src="' + esc(p.cover) + '" alt="" loading="lazy"></a>'
      : '';
    return '<article class="card">' + cover +
      '<div class="card-body">' +
        '<div class="meta"><span class="badge">' + esc(catLabel(p.cat)) + '</span><span>' + esc(p.date) + '</span></div>' +
        '<h2 class="card-title"><a href="#/p/' + encodeURIComponent(p.slug) + '">' + esc(p.title) + '</a></h2>' +
        '<p class="card-excerpt">' + esc(p.excerpt) + '</p>' +
      '</div></article>';
  }

  function listAreaHtml() {
    var list = filtered();
    return '<p class="count">' + (list.length ? list.length + '편' : '') + '</p>' +
      (list.length
        ? '<div class="cards">' + list.map(cardHtml).join('') + '</div>'
        : '<p class="empty">조건에 맞는 글이 없어요.</p>');
  }

  function renderList() {
    var chips = CATS.map(function (c) {
      var n = c.id === 'all' ? posts.length : posts.filter(function (p) { return p.cat === c.id; }).length;
      return '<button class="chip' + (state.cat === c.id ? ' is-on' : '') + '" data-cat="' + c.id + '">' +
        esc(c.label) + ' <span class="n">' + n + '</span></button>';
    }).join('');

    app.innerHTML =
      '<div class="toolbar">' +
        '<div class="search-row"><input id="q" type="search" placeholder="제목·태그로 찾기" value="' + esc(state.q) + '" autocomplete="off" aria-label="글 검색"></div>' +
        '<div class="chips">' + chips + '</div>' +
      '</div>' +
      '<div id="list-area">' + listAreaHtml() + '</div>';

    var input = document.getElementById('q');
    input.addEventListener('input', function () {
      state.q = input.value;
      syncHash(true);
      document.getElementById('list-area').innerHTML = listAreaHtml();
    });

    Array.prototype.forEach.call(document.querySelectorAll('.chip'), function (btn) {
      btn.addEventListener('click', function () {
        state.cat = btn.getAttribute('data-cat');
        syncHash(true);
        Array.prototype.forEach.call(document.querySelectorAll('.chip'), function (b) {
          b.classList.toggle('is-on', b.getAttribute('data-cat') === state.cat);
        });
        document.getElementById('list-area').innerHTML = listAreaHtml();
      });
    });
  }

  /* ---------- 글 뷰 ---------- */

  function renderPost(slug) {
    var idx = -1;
    for (var i = 0; i < posts.length; i++) if (posts[i].slug === slug) idx = i;
    if (idx < 0) {
      app.innerHTML = '<p class="empty">글을 찾을 수 없어요. <a href="#/">목록으로</a></p>';
      return;
    }
    var p = posts[idx];
    document.title = p.title + ' — brew-bro';
    window.scrollTo(0, 0);

    function paint(bodyHtml) {
      var newer = posts[idx - 1];
      var older = posts[idx + 1];
      var pager = '<div class="pager">' +
        (older ? '<a class="grow prev" href="#/p/' + encodeURIComponent(older.slug) + '">← ' + esc(older.title) + '</a>' : '<span class="grow"></span>') +
        (newer ? '<a class="grow next" href="#/p/' + encodeURIComponent(newer.slug) + '">' + esc(newer.title) + ' →</a>' : '') +
        '</div>';

      app.innerHTML =
        '<article class="post">' +
          '<div class="post-head">' +
            '<div class="meta"><span class="badge">' + esc(catLabel(p.cat)) + '</span><span>' + esc(p.date) + '</span></div>' +
            '<h1 class="post-title">' + esc(p.title) + '</h1>' +
            ((p.tags && p.tags.length) ? '<div class="tags">' + p.tags.map(function (t) { return '<span class="tag">#' + esc(t) + '</span>'; }).join('') + '</div>' : '') +
          '</div>' +
          '<div class="body">' + bodyHtml + '</div>' +
          '<div class="post-foot">' +
            pager +
            '<div class="pager"><a class="back" href="#/">전체 글 목록</a>' +
              '<a class="back" href="#/?cat=' + encodeURIComponent(p.cat) + '">' + esc(catLabel(p.cat)) + ' 더 보기</a></div>' +
            '<p class="notice">이 글은 정보 제공을 목적으로 쓰였어요. 금액·일정·조건은 바뀔 수 있으니 실제 이용 전에 원문 공지를 확인하세요.</p>' +
          '</div>' +
        '</article>';
    }

    if (cache[slug]) { paint(cache[slug]); return; }

    app.innerHTML = '<div class="loading">불러오는 중…</div>';
    fetch('posts/' + p.file, { cache: 'no-cache' })
      .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.text(); })
      .then(function (text) { cache[slug] = mdToHtml(text); paint(cache[slug]); })
      .catch(function () {
        app.innerHTML = '<p class="empty">글 본문을 불러오지 못했어요. <a href="#/">목록으로</a></p>';
      });
  }

  /* ---------- 라우터 ---------- */

  function syncHash(replace) {
    var q = [];
    if (state.cat !== 'all') q.push('cat=' + encodeURIComponent(state.cat));
    if (state.q.trim()) q.push('q=' + encodeURIComponent(state.q.trim()));
    var hash = '#/' + (q.length ? '?' + q.join('&') : '');
    if (replace) {
      history.replaceState(null, '', hash);
    } else {
      location.hash = hash;
    }
  }

  function route() {
    var raw = location.hash.replace(/^#/, '') || '/';
    var parts = raw.split('?');
    var path = parts[0] || '/';
    var params = new URLSearchParams(parts[1] || '');

    if (path.indexOf('/p/') === 0) {
      renderPost(decodeURIComponent(path.slice(3)));
      return;
    }

    document.title = 'brew-bro — 생활 꿀팁 · IT·AI · 홈카페 레시피';
    state.cat = params.get('cat') || 'all';
    state.q = params.get('q') || '';
    renderList();
  }

  fetch('posts/index.json', { cache: 'no-cache' })
    .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
    .then(function (data) {
      posts = (data.posts || []).slice().sort(function (a, b) {
        return String(b.published || b.date).localeCompare(String(a.published || a.date));
      });
      window.addEventListener('hashchange', route);
      route();
    })
    .catch(function () {
      app.innerHTML = '<p class="empty">글 목록을 불러오지 못했어요. 잠시 뒤 새로고침해 주세요.</p>';
    });
})();
