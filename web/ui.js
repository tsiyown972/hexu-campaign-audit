const _Fragment=React.Fragment,_jsx=(t,p,k)=>React.createElement(t,k===undefined?p:{...p,key:k}),_jsxs=_jsx;

const {
  useState: S
} = React;
const paths = {
  shield: 'M12 2 3 6v6q1 7 9 10 8-3 9-10V6z M8 12l3 3 5-6',
  work: 'M3 4h18v16H3z M9 4v16 M3 9h6',
  rule: 'M12 6Q8 3 2 5v14q6-2 10 1 4-3 10-1V5q-6-2-10 1v14',
  chart: 'M4 20V9m8 11V3m8 17V13',
  time: 'M4 5v5h5M4 10a9 9 0 1 1 1 7M12 7v6l4 2',
  down: 'M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4',
  plus: 'M4 12h16M12 4v16',
  search: 'M16 16l6 6M18 10a8 8 0 1 1-16 0 8 8 0 1 1 16 0',
  ok: 'M4 12l5 5L20 6',
  warn: 'M12 3 2 21h20zM12 10v4m0 3v.2',
  arrow: 'M3 12h18m-6-6 6 6-6 6',
  close: 'M5 5l14 14M19 5 5 19',
  refresh: 'M20 3v6h-6M20 9a9 9 0 1 0 0 7'
};
function I({
  n,
  size = 17
}) {
  return _jsx("svg", {
    width: size,
    height: size,
    viewBox: "0 0 24 24",
    fill: "none",
    stroke: "currentColor",
    strokeWidth: "1.9",
    strokeLinecap: "round",
    strokeLinejoin: "round",
    children: _jsx("path", {
      d: paths[n]
    })
  });
}
const dim = {
  benefits: '权益互斥',
  context: '场景适配',
  diversity: '内容重复',
  claims: '宣传合规'
};
const status = {
  PASS: '已通过',
  REPAIRED_PENDING_REVIEW: '待复核',
  HUMAN_REVIEW: '需人工',
  BLOCKED: '已拦截',
  TECHNICAL_ERROR: '运行异常',
  accept: '已采纳',
  reject: '已退回',
  escalate: '已登记转审'
};
const pics = {
  T019: '🦴',
  T024: '🍜',
  T038: '🥛',
  T027: '🧺',
  T031: '🐾',
  T002: '🍊',
  T037: '☕',
  T020: '📚'
};
const bg = ['#ffded2', '#ffedc7', '#dbecff', '#d4f1eb', '#e4e3fd', '#ffead5', '#eee2d9', '#e2eef6'];
const state = r => r.decision || r.route,
  pending = r => !r.decision && ['HUMAN_REVIEW', 'REPAIRED_PENDING_REVIEW'].includes(r.route);
function Badge({
  r
}) {
  return _jsx("span", {
    className: 'badge ' + state(r),
    children: status[state(r)]
  });
}
function savefile(data) {
  let a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], {
    type: 'application/json'
  }));
  a.download = '审校记录_' + Date.now() + '.json';
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
function Art() {
  return _jsxs("svg", {
    className: "art",
    viewBox: "0 0 260 130",
    children: [_jsx("circle", {
      cx: "144",
      cy: "73",
      r: "66",
      fill: "#bce8df"
    }), _jsx("circle", {
      cx: "144",
      cy: "73",
      r: "57",
      stroke: "white",
      opacity: ".65",
      fill: "none"
    }), _jsx("ellipse", {
      cx: "146",
      cy: "114",
      rx: "81",
      ry: "8",
      fill: "#88cabb",
      opacity: ".48"
    }), _jsxs("g", {
      transform: "rotate(-27 145 70)",
      children: [_jsx("path", {
        d: "M111 62a14 14 0 1 1-16-23 15 15 0 1 1 27-6h58a15 15 0 1 1 28 6 14 14 0 1 1-16 23Z",
        fill: "#e58c44",
        transform: "translate(0 6)"
      }), _jsx("path", {
        d: "M111 62a14 14 0 1 1-16-23 15 15 0 1 1 27-6h58a15 15 0 1 1 28 6 14 14 0 1 1-16 23Z",
        fill: "#ffc16c"
      }), _jsx("path", {
        d: "M100 31q5-11 14-1M126 40h50",
        stroke: "#ffe3b1",
        strokeWidth: "5",
        strokeLinecap: "round"
      })]
    }), _jsx("circle", {
      cx: "92",
      cy: "85",
      r: "30",
      fill: "#f27859"
    }), _jsx("path", {
      d: "M64 76q40 23 46-15M75 109q2-27 46-20",
      fill: "none",
      stroke: "#fff3df",
      strokeWidth: "5"
    }), _jsxs("g", {
      transform: "translate(180 85) rotate(18)",
      fill: "#28877c",
      children: [_jsx("ellipse", {
        rx: "17",
        ry: "13",
        cy: "10"
      }), [-18, -6, 6, 18].map((x, i) => _jsx("ellipse", {
        cx: x,
        cy: Math.abs(x) - 22,
        rx: "5",
        ry: "7"
      }, i))]
    }), _jsx("path", {
      d: "M40 38h16m-8-8v16m167 33h14m-7-7v14",
      stroke: "#59baa7",
      strokeWidth: "3",
      strokeLinecap: "round"
    })]
  });
}
function App({
  data
}) {
  const storage = 'hexu-rc1-' + (window.DATA ? 'preview' : 'local');
  const [rows, set] = S(() => {
    try {
      return JSON.parse(localStorage.getItem(storage)) || data.seed;
    } catch {
      return data.seed;
    }
  });
  const [id, pick] = S(rows[0].id),
    [page, go] = S(0),
    [filter, F] = S('全部'),
    [q, Q] = S(''),
    [modal, M] = S(''),
    [note, N] = S(''),
    [err, E] = S(''),
    [busy, B] = S(false),
    [key, K] = S('T019');
  function update(next) {
    try {
      localStorage.setItem(storage, JSON.stringify(next));
    } catch {
      alert('浏览器未允许存储，记录只在本页有效，请导出备份。');
    }
    set(next);
  }
  function show(x) {
    N('');
    E('');
    M(x);
  }
  const visible = rows.filter(x => (filter === '全部' || (filter === '待处理' ? pending(x) : filter === '已拦截' ? x.route === 'BLOCKED' : !!x.decision)) && (x.name + x.id + x.original.campaign_id).toLowerCase().includes(q.toLowerCase()));
  const r = visible.find(x => x.id === id) || visible[0];
  const decisions = rows.filter(x => x.decision).sort((x, y) => y.when - x.when);
  function open(x) {
    F('全部');
    Q('');
    pick(x.id);
    go(0);
  }
  function review(e) {
    e.preventDefault();
    if (!note.trim()) return E('请说明处理理由');
    const next = {
      ...r,
      decision: modal,
      note: note.trim(),
      when: Date.now()
    };
    update(rows.map(x => x === r ? next : x));
    show('');
    open(next);
  }
  async function audit(e) {
    e.preventDefault();
    let d = Object.fromEntries(new FormData(e.target));
    let paid = d.paid === 'on';
    if (paid && !confirm('将发送当前模拟活动和参考案例至 DeepSeek，预计 4 次请求，最多 8 次。继续吗？')) return;
    B(true);
    E('');
    try {
      let res = await fetch('/audit', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-Local-UI': '1'
        },
        body: JSON.stringify({
          key,
          paid,
          stack: d.stack === 'auto' ? null : d.stack === 'yes',
          headline: d.headline.trim() || null,
          claim: d.claim.trim() || null
        })
      });
      if (!res.ok) throw Error('运行失败，请检查本地终端与接口设置。');
      let x = await res.json();
      x.name = d.name.trim() || x.name;
      x.id = key + '-' + Date.now();
      update([x, ...rows]);
      open(x);
      show('');
    } catch (e) {
      E(e.message);
    } finally {
      B(false);
    }
  }
  const rule = x => data.rules.find(y => y.rule_id === x);
  let first = r?.original.slots[0],
    facts = first?.facts,
    after = r?.final.slots[0],
    isPet = r?.original.campaign_id === 'P3-019';
  const colors = x => bg[Object.keys(pics).indexOf(x.id.slice(0, 4))] || '#daf1ed';
  return _jsxs(_Fragment, {
    children: [_jsx("header", {
      children: _jsxs("div", {
        className: "wrap nav",
        children: [_jsxs("b", {
          className: "brand",
          children: [_jsx(I, {
            n: "shield",
            size: 28
          }), "\u6838\u5E8F"]
        }), _jsx("span", {
          className: "sub",
          children: "\u8425\u9500\u5BA1\u6821\u5E73\u53F0"
        }), ['审校工作台', '规则库', '数据概览', '复核记录'].map((t, i) => _jsxs("button", {
          className: page === i ? 'active' : '',
          onClick: () => go(i),
          children: [_jsx(I, {
            n: ['work', 'rule', 'chart', 'time'][i]
          }), t]
        }, t)), _jsx("span", {
          className: "spacer"
        }), _jsxs("span", {
          className: "mode",
          children: ["\u25CF\u3000", window.DATA ? '离线演示' : data.live ? '模型可用' : '本地规则']
        }), _jsx("b", {
          className: "avatar",
          children: "\u5F20"
        })]
      })
    }), _jsxs("main", {
      className: "wrap",
      children: [_jsxs("div", {
        className: "toolbar",
        children: [_jsxs("div", {
          children: [_jsx("h1", {
            children: ['活动审校', '审校规则库', '数据概览', '复核记录'][page]
          }), _jsx("small", {
            children: ['检查推广活动中的风险，核对证据并复核修复建议。', '48 条模拟业务规则，按审校维度分类。', '当前浏览器中的模拟活动，含预载案例及新建记录。', '复核意见仅保存在当前浏览器，不会发布或发送至外部。'][page]
          })]
        }), _jsx("span", {
          className: "spacer"
        }), _jsxs("button", {
          onClick: () => savefile(rows),
          children: [_jsx(I, {
            n: "down"
          }), "\u5BFC\u51FA\u8BB0\u5F55"]
        }), page === 0 && _jsxs("button", {
          className: "primary",
          onClick: () => show('create'),
          children: [_jsx(I, {
            n: "plus"
          }), window.DATA ? '选择案例' : '新建审校']
        })]
      }), page === 0 && _jsxs("div", {
        className: "layout",
        children: [_jsxs("aside", {
          className: "card",
          children: [_jsxs("div", {
            className: "in",
            children: [_jsxs("h3", {
              children: ["\u6D3B\u52A8\u961F\u5217 ", _jsx("small", {
                children: rows.length
              })]
            }), _jsxs("label", {
              className: "search",
              children: [_jsx(I, {
                n: "search"
              }), _jsx("input", {
                placeholder: "\u641C\u7D22\u6D3B\u52A8\u540D\u79F0\u6216\u7F16\u53F7",
                value: q,
                onChange: e => Q(e.target.value)
              })]
            }), _jsx("div", {
              className: "tabs",
              children: ['全部', '待处理', '已拦截', '已复核'].map(f => _jsx("button", {
                className: filter === f ? 'chosen' : '',
                onClick: () => F(f),
                children: f
              }, f))
            })]
          }), _jsxs("div", {
            className: "list",
            children: [visible.map(x => _jsxs("button", {
              className: 'row ' + (r === x ? 'selected' : ''),
              onClick: () => pick(x.id),
              children: [_jsx("span", {
                className: "thumb",
                style: {
                  background: colors(x)
                },
                children: pics[x.id.slice(0, 4)] || '🎟️'
              }), _jsxs("div", {
                className: "grow",
                children: [_jsx("b", {
                  children: x.name
                }), _jsxs("small", {
                  children: [x.id.slice(0, 4), "\u3000\xB7\u3000", x.findings.length, " \u9879\u98CE\u9669"]
                })]
              }), _jsx(Badge, {
                r: x
              })]
            }, x.id)), !visible.length && _jsx("p", {
              children: "\u6CA1\u6709\u7B26\u5408\u6761\u4EF6\u7684\u6D3B\u52A8"
            })]
          })]
        }), r ? _jsxs("div", {
          className: "body",
          children: [_jsxs("div", {
            className: "card summary",
            children: [_jsxs("div", {
              className: "hero",
              children: [_jsxs("div", {
                children: [_jsxs("small", {
                  children: [r.original.campaign_id, "\u3000 /\u3000", r.original.context.city, "\u3000 /\u3000", r.mode === 'live' ? 'DeepSeek + 规则' : r.mode==='historical'?'历史输出回放':'规则回放']
                }), _jsxs("h2", {
                  children: [r.name, " ", _jsx(Badge, {
                    r: r
                  })]
                }), _jsxs("span", {
                  children: [facts.product_name, "\u3000 \xA5", (facts.price_cents / 100).toFixed(2), "\u3000\xB7\u3000\u4F18\u60E0\u5238 \xA5", facts.coupon.value_cents / 100]
                })]
              }), isPet ? _jsx(Art, {}) : _jsx("span", {
                className: "big",
                children: pics[r.id.slice(0, 4)] || '🎟️'
              })]
            }), _jsx("div", {
              className: "dims",
              children: Object.entries(dim).map(([k, v]) => {
                let num = r.findings.filter(x => x.dimension === k).length;
                let failed = r.failed_branches.includes(k);
                return _jsxs("div", {
                  className: failed || num ? 'hot' : '',
                  children: [_jsx(I, {
                    n: failed || num ? 'warn' : 'ok'
                  }), v, _jsx("small", {
                    children: failed ? '异常' : num ? num + ' 项' : '通过'
                  })]
                }, k);
              })
            })]
          }), _jsxs("div", {
            className: "card detail",
            children: [_jsxs("section", {
              children: [_jsxs("div", {
                className: "flex",
                children: [_jsxs("h3", {
                  children: ["\u98CE\u9669\u5B9A\u4F4D ", _jsx("small", {
                    children:r.review_groups.length+' 组 / '+r.findings.length+' 条'
                  })]
                }), _jsx("span", {
                  className: "spacer"
                }), _jsx("button", {
                  className: "text",
                  onClick: () => show('raw'),
                  children: "\u67E5\u770B\u539F\u59CB\u6570\u636E \u2197"
                })]
              }), r.technical_error && _jsx("p", {
                children: "\u90E8\u5206\u68C0\u6D4B\u5931\u8D25\uFF0C\u8BF7\u67E5\u770B\u6570\u636E\u4E2D\u7684 failed_branches\uFF0C\u5F53\u524D\u7ED3\u679C\u4E0D\u53EF\u7528\u4E8E\u653E\u884C\u3002"
              }), !r.findings.length && !r.technical_error && _jsx("p", {
                children: "\u672C\u6B21\u68C0\u67E5\u672A\u547D\u4E2D\u98CE\u9669\u89C4\u5219\u3002\u8BF7\u5728\u53D1\u5E03\u524D\u6838\u5B9E\u7269\u6599\u548C\u9002\u7528\u6761\u4EF6\u3002"
              }), r.skipped.map((x,i)=>_jsx('p',{className:'hot',children:'已撤回 · '+x.reason},i)), r.review_groups.map((g,j)=>_jsxs('details',{open:g.rules.length===1,children:[_jsx('summary',{style:{cursor:'pointer',fontWeight:600},children:g.location+' · '+g.topic+' · '+g.rules.join(' / ')}),r.findings.filter(f=>f.location===g.location&&g.rules.includes(f.rule_id)).map((f,i)=>_jsxs("div", {
                className: "finding",
                children: [_jsxs("div", {
                  className: "flex",
                  children: [_jsx("strong", {
                    children: f.priority
                  }), _jsx("b", {
                    children: f.rule_id === 'R01' ? '优惠叠加承诺与商品规则冲突' : f.explanation
                  }), _jsx("span", {
                    className: "spacer"
                  }), _jsxs("button", {
                    className: "text",
                    onClick: () => show(f.rule_id),
                    children: [f.rule_id, " \xB7 \u67E5\u770B\u89C4\u5219"]
                  })]
                }), f.rule_id === 'R01' ? _jsxs("div", {
                  className: "evidence",
                  children: [_jsxs("div", {
                    children: [_jsxs("small", {
                      children: ["\u63A8\u5E7F\u7269\u6599 \xB7 ", f.location]
                    }), "\u627F\u8BFA\u53EF\u4E0E\u5176\u4ED6\u4F18\u60E0\u53E0\u52A0"]
                  }), _jsx(I, {
                    n: "arrow"
                  }), _jsxs("div", {
                    children: [_jsxs("small", {
                      children: ["\u5546\u54C1\u76EE\u5F55 \xB7 ", r.original.slots.find(s => s.slot_id === f.location)?.item_id]
                    }), "\u8BE5\u4F18\u60E0\u5238\u4E0D\u53EF\u53E0\u52A0"]
                  })]
                }) : _jsxs("p", {
                  children: [f.location, "\u3000", rule(f.rule_id)?.criterion]
                }), _jsxs("small", {
                  children: [f.origin === 'deterministic' ? '规则命中' : '模型判断', "\u3000\xB7\u3000", f.evidence.path, "\u3000", JSON.stringify(f.evidence.value).slice(0, 72)]
                })]
              }, i))]},j))]
            }), _jsxs("section", {
              children: [_jsxs("div", {
                className: "flex",
                children: [_jsx("h3", {
                  children: "\u4FEE\u590D\u5EFA\u8BAE"
                }), _jsx("span", {
                  className: "spacer"
                }), _jsx("span", {
                  className: "teal",
                  children: r.guard.facts_ok ? '✓ 目录事实校验通过' : '事实校验未通过'
                })]
              }), r.actions.map((a, i) => {
                const slot = obj => obj.slots.find(s => s.slot_id === a.slot_id)?.facts;
                const product = f => f.product_name + ' · ' + f.item_id + ' · ¥' + f.price_cents / 100;
                return _jsx("div", {
                  className: "change",
                  children: a.action === 'replace' ? _jsxs(_Fragment, {
                    children: [_jsx("span", {
                      children: product(slot(r.original))
                    }), _jsx(I, {
                      n: "arrow"
                    }), _jsx("b", {
                      children: product(slot(r.final))
                    })]
                  }) : a.action === 'reorder' ? '调整顺序　' + a.slot_ids.join(' → ') : '补充说明　' + r.rendered_cards.find(c => c.slot_id === a.slot_id)?.notices.join('，')
                }, i);
              }), r.cross && _jsx("p", {
                className: "caution",
                children: "\u8DE8\u7C7B\u76EE\u66FF\u6362\u53EF\u80FD\u504F\u79BB\u6D3B\u52A8\u76EE\u6807\u3002\u8BF7\u9000\u56DE\u6216\u767B\u8BB0\u8F6C\u5BA1\uFF0C\u6682\u4E0D\u5141\u8BB8\u76F4\u63A5\u91C7\u7EB3\u3002"
              }), r.postcheck_findings.length > 0 && _jsxs("p", {
                children: ["\u590D\u68C0\u4ECD\u547D\u4E2D ", r.postcheck_findings.map(x => x.rule_id).join('、'), "\uFF0C\u9700\u4EBA\u5DE5\u6838\u67E5\u3002"]
              }), !r.actions.length && _jsx("p", {
                children: r.route === 'PASS' ? '保留原始活动。' : '保留原始活动，不自动改写。'
              })]
            }), _jsx("footer", {
              children: r.decision ? _jsxs("div", {
                children: [_jsxs("b", {
                  children: [status[r.decision], "\u3000"]
                }), r.note]
              }) : r.route === 'PASS' ? _jsx("span", {
                children: "\u672A\u89E6\u53D1\u590D\u6838\uFF0C\u672A\u53D1\u5E03"
              }) : _jsxs(_Fragment, {
                children: [_jsx("small", {
                  children: "\u4EC5\u8BB0\u5F55\u672C\u5730\u51B3\u5B9A"
                }), _jsx("span", {
                  className: "spacer"
                }), _jsx("button", {
                  onClick: () => show('reject'),
                  children: "\u9000\u56DE\u4FEE\u6539"
                }), _jsx("button", {
                  onClick: () => show('escalate'),
                  className: "primary",
                  children: "\u767B\u8BB0\u8F6C\u5BA1"
                }), !r.cross && r.route === 'REPAIRED_PENDING_REVIEW' && r.guard.ok && !r.postcheck_findings.length && _jsx("button", {
                  className: "primary",
                  onClick: () => show('accept'),
                  children: "\u91C7\u7EB3\u5EFA\u8BAE"
                })]
              })
            })]
          })]
        }, r.id) : _jsx("div", {
          className: "card detail",
          children: _jsx("p", {
            children: "\u8BF7\u66F4\u6362\u7B5B\u9009\u6761\u4EF6"
          })
        })]
      }), page === 1 && _jsx("div", {
        className: "rules",
        children: Object.entries(dim).map(([k, v]) => _jsxs("section", {
          className: "card",
          children: [_jsx("h3", {
            children: v
          }), data.rules.filter(x => x.dimension === k).map(x => _jsxs("p", {
            children: [_jsxs("button", {
              className: "text",
              onClick: () => show(x.rule_id),
              children: [x.rule_id, " \xB7 ", x.priority]
            }), "\u3000", x.criterion]
          }, x.rule_id))]
        }, k))
      }), page === 2 && _jsxs("section", {
        className: "card",
        children: [_jsx("h3", {
          children: "\u5904\u7406\u8FDB\u5EA6"
        }), _jsxs("p", {
          children: ["\u5171 ", rows.length, " \u6761\u6D3B\u52A8\uFF0C\u5DF2\u8BB0\u5F55\u4EBA\u5DE5\u51B3\u5B9A ", decisions.length, " \u6761\uFF0C\u5176\u4E2D\u91C7\u7EB3 ", rows.filter(x => x.decision === 'accept').length, " \u6761\u3002\u4EE5\u4E0B\u6309\u7A0B\u5E8F\u521D\u59CB\u5904\u7406\u7ED3\u679C\u7EDF\u8BA1\u3002"]
        }), ['PASS', 'REPAIRED_PENDING_REVIEW', 'HUMAN_REVIEW', 'BLOCKED', 'TECHNICAL_ERROR'].map(k => {
          let count = rows.filter(x => x.route === k).length;
          return _jsxs("p", {
            children: [status[k], "\u3000", count, _jsx("progress", {
              value: count,
              max: rows.length
            })]
          }, k);
        }), _jsxs("small", {
          children: ["\u5DF2\u8C03\u7528\u6A21\u578B\u7684\u6D3B\u52A8 ", rows.filter(x => x.mode === 'live').length, " \u6761\uFF0C\u63A5\u53E3\u62A5\u544A ", rows.reduce((n, x) => n + x.execution.reported_tokens, 0), " tokens\u3002\u4EE5\u4E0A\u6570\u636E\u4E0D\u80FD\u7528\u4E8E\u4F30\u7B97\u7EBF\u4E0A\u51C6\u786E\u7387\u3002"]
        })]
      }), page === 3 && _jsxs("section", {
        className: "card",
        children: [!decisions.length && _jsx("p", {
          children: "\u6682\u65E0\u8BB0\u5F55\u3002\u5728\u5BA1\u6821\u5DE5\u4F5C\u53F0\u63D0\u4EA4\u610F\u89C1\u540E\u53EF\u5728\u8FD9\u91CC\u67E5\u770B\u3002"
        }), decisions.map(x => _jsxs("div", {
          className: "finding",
          children: [_jsxs("div", {
            className: "flex",
            children: [_jsx(Badge, {
              r: x
            }), _jsx("button", {
              className: "text",
              onClick: () => open(x),
              children: x.name
            }), _jsx("small", {
              children: new Date(x.when).toLocaleString()
            })]
          }), _jsx("p", {
            children: x.note
          })]
        }, x.id))]
      }), _jsx("small", {
        className: "foot",
        children: "\u6A21\u62DF\u4E1A\u52A1\u8D44\u6599\u3000\xB7\u3000\u79BB\u7EBF\u68C0\u67E5\u53EA\u8986\u76D6\u53EF\u9A8C\u8BC1\u7684\u89C4\u5219\uFF0C\u672A\u547D\u4E2D\u4E0D\u4EE3\u8868\u5408\u89C4\u3002\u590D\u6838\u8BB0\u5F55\u4FDD\u5B58\u5728\u672C\u6D4F\u89C8\u5668\u3002"
      })]
    }), modal && _jsx("div", {
      className: "veil",
      onClick: () => !busy && show(''),
      children: _jsxs("section", {
        className: "card modal",
        role: "dialog",
        onClick: e => e.stopPropagation(),
        children: [_jsxs("div", {
          className: "flex",
          children: [_jsx("h3", {
            children: status[modal] || {
              create: window.DATA ? '选择预载案例' : '基于活动模板新建审校',
              raw: '审校数据',
              reject: '退回修改',
              accept: '采纳建议',
              escalate: '登记转审'
            }[modal] || modal
          }), _jsx("span", {
            className: "spacer"
          }), _jsx("button", {
            disabled: busy,
            onClick: () => show(''),
            children: _jsx(I, {
              n: "close"
            })
          })]
        }), modal === 'create' ? window.DATA ? _jsxs(_Fragment, {
          children: [rows.map(x => _jsxs("button", {
            className: "row",
            onClick: () => {
              open(x);
              show('');
            },
            children: [x.id, " \xB7 ", x.name, _jsx("span", {
              className: "spacer"
            }), _jsx(Badge, {
              r: x
            })]
          }, x.id)), _jsx("small", {
            children: "\u72EC\u7ACB\u6F14\u793A\u7248\u4F7F\u7528\u9884\u5148\u6267\u884C\u7684\u7ED3\u679C\u3002\u65B0\u5EFA\u6D3B\u52A8\u8BF7\u542F\u52A8\u672C\u5730 Python \u670D\u52A1\u3002"
          })]
        }) : _jsxs("form", {
          onSubmit: audit,
          children: [_jsxs("label", {
            children: ["\u6D3B\u52A8\u6A21\u677F \xB7 120 \u6761\u6A21\u62DF\u5F00\u53D1\u6837\u672C", _jsx("select", {
              value: key,
              onChange: e => K(e.target.value),
              children: Object.entries(data.templates).map(([k, v]) => _jsxs("option", {
                value: k,
                children: [k, "\u3000", v]
              }, k))
            })]
          }), _jsxs("label", {
            children: ["\u6D3B\u52A8\u540D\u79F0", _jsx("input", {
              name: "name",
              maxLength: "32",
              placeholder: "\u7559\u7A7A\u6CBF\u7528\u6A21\u677F\u540D\u79F0"
            })]
          }), _jsxs("label", {
            children: ["\u9996\u4E2A\u5546\u54C1\u6807\u9898", _jsx("input", {
              maxLength: "120",
              name: "headline",
              placeholder: "\u7559\u7A7A\u6CBF\u7528\u539F\u6587"
            })]
          }), _jsxs("label", {
            children: ["\u9996\u4E2A\u5546\u54C1\u7684\u5BA3\u4F20\u8BED", _jsx("input", {
              maxLength: "120",
              name: "claim",
              placeholder: "\u5982 \u5168\u7F51\u6700\u4F4E\u4EF7\uFF0C\u4E70\u8D35\u53CC\u500D\u8D54"
            })]
          }), _jsxs("label", {
            children: ["\u7269\u6599\u662F\u5426\u627F\u8BFA\u53E0\u52A0", _jsxs("select", {
              name: "stack",
              children: [_jsx("option", {
                value: "auto",
                children: "\u4FDD\u7559\u539F\u8BBE\u5B9A"
              }), _jsx("option", {
                value: "yes",
                children: "\u627F\u8BFA\u53E0\u52A0"
              }), _jsx("option", {
                value: "no",
                children: "\u4E0D\u627F\u8BFA\u53E0\u52A0"
              })]
            })]
          }), _jsx("small", {
            children: "\u4EC5\u4FEE\u6539\u9996\u4E2A\u5C55\u793A\u4F4D\u3002\u5546\u54C1\u4E8B\u5B9E\u9501\u5B9A\uFF0C\u6D3B\u52A8\u4EE5\u6A21\u677F\u5185\u7684\u6A21\u62DF\u65F6\u95F4\u4E3A\u51C6\u3002\u9ED8\u8BA4\u89C4\u5219\u56DE\u653E\uFF0C\u5BA3\u4F20\u8BED\u4E0E\u53E0\u52A0\u58F0\u660E\u6309\u72EC\u7ACB\u5B57\u6BB5\u68C0\u67E5\u3002"
          }), data.live && _jsxs("label", {
            children: [_jsx("input", {
              type: "checkbox",
              name: "paid"
            }), " \u542F\u7528 DeepSeek\uFF0C\u6309\u6B21\u6D88\u8017\u989D\u5EA6"]
          }), _jsx("button", {
            disabled: busy,
            className: "primary",
            children: busy ? '审校中…' : '开始审校'
          })]
        }) : modal === 'raw' ? _jsxs(_Fragment, {
          children: [_jsx("button", {
            onClick: () => savefile(r),
            children: "\u4E0B\u8F7D JSON"
          }), _jsx("pre", {
            children: JSON.stringify(r, null, 2)
          })]
        }) : rule(modal) ? _jsxs(_Fragment, {
          children: [_jsxs("p", {
            children: [dim[rule(modal).dimension], " \xB7 ", rule(modal).priority]
          }), _jsx("p", {
            children: rule(modal).criterion
          }), _jsx("small", {
            children: rule(modal).exceptions
          })]
        }) : _jsxs("form", {
          onSubmit: review,
          children: [_jsxs("p", {
            children: [r.name, "\u3000\xB7\u3000", r.id.slice(0, 4)]
          }), _jsx("textarea", {
            value: note,
            maxLength: "300",
            onChange: e => N(e.target.value),
            required: true,
            placeholder: "\u8BF7\u586B\u5199\u5224\u65AD\u4F9D\u636E\u4E0E\u5904\u7406\u5EFA\u8BAE"
          }), _jsx("small", {
            children: "\u63D0\u4EA4\u540E\u672C\u6761\u8BB0\u5F55\u9501\u5B9A\u3002\u4E0D\u4F1A\u5B9E\u9645\u53D1\u5E03\u3001\u4FEE\u6539\u76EE\u5F55\u6216\u901A\u77E5\u4ED6\u4EBA\u3002"
          }), _jsx("button", {
            className: "primary",
            children: "\u786E\u8BA4\u63D0\u4EA4"
          })]
        }), err && _jsx("p", {
          className: "hot",
          children: err
        })]
      })
    })]
  });
}
const init = data => ReactDOM.createRoot(document.getElementById('root')).render(_jsx(App, {
  data: data
}));
window.DATA ? init(window.DATA) : fetch('/start').then(r => r.json()).then(init).catch(() => document.getElementById('root').textContent = '请使用 python server.py 启动工作台');
