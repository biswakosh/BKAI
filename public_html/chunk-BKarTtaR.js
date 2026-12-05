import{a as Q,c as X,d as ae,f as ee,h as te,i as K,l as Y,o as U,p as ne,r as J,s as W,u as Z}from"./chunk-_FYf794d.js?v=bk3";import"./chunk-BOIvMVCR.js?v=bk3";import{$n as vy,F as $m,Ht as Wm,Mn as mC,bt as O_,ft as MT,jt as Tu,lr as y_,yn as ds}from"./main-HYJO72LW.js?v=bk3";var T=()=>[`Event`,`Fires when`];var A=()=>[`Header`,`Description`];var P={create:`curl https://api.bkai.org/v1/webhooks \\
  -H "Authorization: Bearer $BK_AI_API_KEY" \\
  -H "Content-Type: application/json" \\
  -d '{
    "url": "https://example.com/api/bk-ai/webhook",
    "events": ["image.batch.completed", "agent.run.*"]
  }'

# -> { "id": "wh_31xk", "secret": "whsec_Zk83jf...", ... }`,verify:`import { createHmac, timingSafeEqual } from "node:crypto";

export async function POST(req: Request) {
  const body = await req.text();
  const timestamp = req.headers.get("bk-ai-timestamp") ?? "";
  const signature = req.headers.get("bk-ai-signature") ?? "";

  // Reject stale deliveries (> 5 minutes) to prevent replay.
  if (Math.abs(Date.now() / 1000 - Number(timestamp)) > 300) {
    return new Response("stale", { status: 400 });
  }

  const expected = createHmac("sha256", process.env.BK_AI_WEBHOOK_SECRET!)
    .update(\`\${timestamp}.\${body}\`)
    .digest("hex");

  const valid =
    signature.length === expected.length &&
    timingSafeEqual(Buffer.from(signature), Buffer.from(expected));

  if (!valid) return new Response("invalid signature", { status: 401 });

  const event = JSON.parse(body);
  // handle event.type, event.data ...

  return new Response("ok", { status: 200 });
}`};var w=class l{code=P;signedPayload=`{timestamp}.{body}`;static ɵfac=function(r){return new(r||l)};static ɵcmp=mC({type:l,selectors:[[`app-webhooks-page`]],hostAttrs:[1,`contents`],decls:114,vars:7,consts:[[`heading`,`Webhooks`,`description`,`Webhooks push events to your server as they happen — async job completions, agent lifecycle transitions and billing alerts — so you never have to poll.`],[`heading`,`Create an endpoint`],[`method`,`POST`,`path`,`/v1/webhooks`],[`appDocP`,``],[`language`,`bash`,`filename`,`terminal`,3,`code`],[`heading`,`Events`],[3,`headers`],[`appDocRow`,``],[`appDocCell`,``],[`appDocCode`,``],[`heading`,`Verify signatures`],[`language`,`typescript`,`filename`,`app/api/bk-ai/webhook/route.ts`,3,`code`],[`heading`,`Delivery and retries`],[`appDocList`,``],[`app-doc-list-item`,``],[1,`font-medium`,`text-foreground`],[`type`,`info`]],template:function(r,d){r&1&&(ds(0,`app-doc-page`,0),Wm(1,`app-doc-h2`,1)(2,`app-doc-endpoint`,2),ds(3,`p`,3),y_(4,` Register an HTTPS URL and the events you care about. Each endpoint gets its own signing secret, shown once at creation. `),Tu(),Wm(5,`app-doc-code`,4)(6,`app-doc-h2`,5),ds(7,`app-doc-table`,6)(8,`tr`,7)(9,`td`,8)(10,`code`,9),y_(11,`image.batch.completed`),Tu()(),ds(12,`td`,8),y_(13,`An async image batch finishes; payload includes signed URLs.`),Tu()(),ds(14,`tr`,7)(15,`td`,8)(16,`code`,9),y_(17,`video.render.completed`),Tu()(),ds(18,`td`,8),y_(19,`A video render finishes (or fails, with a reason).`),Tu()(),ds(20,`tr`,7)(21,`td`,8)(22,`code`,9),y_(23,`voice.render.completed`),Tu()(),ds(24,`td`,8),y_(25,`A long-form speech job finishes.`),Tu()(),ds(26,`tr`,7)(27,`td`,8)(28,`code`,9),y_(29,`agent.run.awaiting_approval`),Tu()(),ds(30,`td`,8),y_(31,`An agent run pauses on a gated action.`),Tu()(),ds(32,`tr`,7)(33,`td`,8)(34,`code`,9),y_(35,`agent.run.completed`),Tu()(),ds(36,`td`,8),y_(37,`An agent run completes with its verified result.`),Tu()(),ds(38,`tr`,7)(39,`td`,8)(40,`code`,9),y_(41,`agent.run.failed`),Tu()(),ds(42,`td`,8),y_(43,`An agent run fails or exhausts max_steps.`),Tu()(),ds(44,`tr`,7)(45,`td`,8)(46,`code`,9),y_(47,`billing.credits.low`),Tu()(),ds(48,`td`,8),y_(49,`Remaining monthly credits drop below your alert threshold.`),Tu()(),ds(50,`tr`,7)(51,`td`,8)(52,`code`,9),y_(53,`key.auto_revoked`),Tu()(),ds(54,`td`,8),y_(55,`A leaked key is detected and revoked by our scanners.`),Tu()()(),ds(56,`p`,3),y_(57,` Wildcards are supported per resource, e.g. `),ds(58,`code`,9),y_(59,`agent.run.*`),Tu(),y_(60,` subscribes to every agent run transition. `),Tu(),Wm(61,`app-doc-h2`,10),ds(62,`p`,3),y_(63,` Every delivery is signed with HMAC-SHA256. Verify the `),ds(64,`code`,9),y_(65,`BK AI-Signature`),Tu(),y_(66,` header before trusting a payload — and always compare with a timing-safe function. `),Tu(),ds(67,`app-doc-table`,6)(68,`tr`,7)(69,`td`,8)(70,`code`,9),y_(71,`BK AI-Signature`),Tu()(),ds(72,`td`,8),y_(73,` Hex HMAC of `),ds(74,`code`,9),y_(75),Tu(),y_(76,` using your endpoint secret. `),Tu()(),ds(77,`tr`,7)(78,`td`,8)(79,`code`,9),y_(80,`BK AI-Timestamp`),Tu()(),ds(81,`td`,8),y_(82,`Unix seconds when the delivery was signed.`),Tu()(),ds(83,`tr`,7)(84,`td`,8)(85,`code`,9),y_(86,`BK AI-Event-Id`),Tu()(),ds(87,`td`,8),y_(88,`Unique delivery ID — use it to deduplicate retries.`),Tu()()(),Wm(89,`app-doc-code`,11)(90,`app-doc-h2`,12),ds(91,`ul`,13)(92,`li`,14),y_(93,` Respond with a `),ds(94,`code`,9),y_(95,`2xx`),Tu(),y_(96,` within 10 seconds — do heavy work async after acknowledging. `),Tu(),ds(97,`li`,14),y_(98,` Failed deliveries retry with exponential backoff: 1m, 5m, 30m, 2h, 12h, then the endpoint is paused and admins are emailed. `),Tu(),ds(99,`li`,14),y_(100,` Deliveries can arrive out of order and, rarely, more than once — deduplicate on `),ds(101,`code`,9),y_(102,`BK AI-Event-Id`),Tu(),y_(103,`. `),Tu(),ds(104,`li`,14),y_(105,` Replay any event from the last 30 days in `),ds(106,`span`,15),y_(107,`Dashboard → Webhooks → Deliveries`),Tu(),y_(108,`. `),Tu()(),ds(109,`app-doc-callout`,16),y_(110,` Developing locally? `),ds(111,`code`),y_(112,`bk-ai listen --forward localhost:3000/api/bk-ai/webhook`),Tu(),y_(113,` tunnels events to your machine with the same signatures as production. `),Tu()()),r&2&&(MT(5),$m(`code`,d.code.create),MT(2),$m(`headers`,O_(5,T)),MT(60),$m(`headers`,O_(6,A)),MT(8),vy(d.signedPayload),MT(14),$m(`code`,d.code.verify))},dependencies:[Q,Z,U,J,K,W,X,Y,ee,te,ne,ae],encapsulation:2})};export{w as WebhooksPage};