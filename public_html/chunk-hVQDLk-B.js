import{a as Q,c as X,l as Y,m as oe,o as U,r as J,t as E$1,u as Z}from"./chunk-_FYf794d.js?v=bk3";import"./chunk-BOIvMVCR.js?v=bk3";import{Dn as jb,F as $m,Ht as Wm,Mn as mC,ft as MT,jt as Tu,lr as y_,mt as Mm,n as Pt,yn as ds}from"./main-HYJO72LW.js?v=bk3";function _(a,s){if(a&1&&(ds(0,`p`,9),y_(1,` Sign up at `),ds(2,`a`,15),y_(3,`bkai.org/signup`),Tu(),y_(4,` — the Starter plan includes 1,000 free credits, no card required. Then create a key in `),ds(5,`span`,16),y_(6,`Settings → API Keys`),Tu(),y_(7,`. Keys look like `),ds(8,`code`,17),y_(9,`bk_live_a1b2c3…`),Tu(),y_(10,` and are shown once, so store yours in a secret manager. `),Tu(),Wm(11,`app-doc-code`,18)),a&2){let i=jb();MT(11),$m(`code`,i.code.env)}}function P(a,s){if(a&1&&(ds(0,`p`,9),y_(1,` Typed SDKs are available for TypeScript, Python and Go. The raw REST API works with any HTTP client if you prefer. `),Tu(),Wm(2,`app-doc-code`,19)),a&2){let i=jb();MT(2),$m(`code`,i.code.install)}}function E(a,s){if(a&1&&(ds(0,`p`,9),y_(1,` Send a chat completion. The same request shape works for every model on the platform. `),Tu(),Wm(2,`app-doc-code`,20)(3,`app-doc-code`,21)),a&2){let i=jb();MT(2),$m(`code`,i.code.curl),MT(),$m(`code`,i.code.main)}}function b(a,s){if(a&1&&(ds(0,`p`,9),y_(1,` Pass `),ds(2,`code`,17),y_(3,`stream: true`),Tu(),y_(4,` to receive server-sent events as tokens are generated — first tokens typically arrive in under 100ms. `),Tu(),Wm(5,`app-doc-code`,22)),a&2){let i=jb();MT(5),$m(`code`,i.code.stream)}}var T={env:`BK_AI_API_KEY=bk_live_a1b2c3d4e5f6...`,install:`npm install @bk-ai/sdk
# or: pip install bk-ai / go get github.com/bk-ai/bk-ai-go`,curl:`curl https://api.bkai.org/v1/chat/completions \\
  -H "Authorization: Bearer $BK_AI_API_KEY" \\
  -H "Content-Type: application/json" \\
  -d '{
    "model": "bk-ai-v4",
    "messages": [
      { "role": "user", "content": "Write a haiku about latency." }
    ]
  }'`,main:`import BKAI from "@bk-ai/sdk";

const client = new BKAI({ apiKey: process.env.BK_AI_API_KEY });

const completion = await client.chat.completions.create({
  model: "bk-ai-v4",
  messages: [{ role: "user", content: "Write a haiku about latency." }],
});

console.log(completion.choices[0].message.content);`,stream:`const stream = await client.chat.completions.create({
  model: "bk-ai-v4",
  messages: [{ role: "user", content: "Explain vector search simply." }],
  stream: true,
});

for await (const chunk of stream) {
  process.stdout.write(chunk.choices[0]?.delta?.content ?? "");
}`};var v=class a{code=T;static ɵfac=function(i){return new(i||a)};static ɵcmp=mC({type:a,selectors:[[`app-quickstart-page`]],hostAttrs:[1,`contents`],decls:33,vars:0,consts:[[`heading`,`Quickstart`,`description`,`From zero to your first streamed completion in under five minutes. Everything here works on the free Starter plan.`],[`heading`,`Get started`],[`appDocStep`,`Create an account and grab an API key`],[`appDocStep`,`Install the SDK`],[`appDocStep`,`Make your first request`],[`appDocStep`,`Stream the response`],[`type`,`warning`],[`routerLink`,`/docs/authentication`,1,`font-medium`,`underline`,`underline-offset-4`],[`heading`,`Where to go next`],[`appDocP`,``],[`routerLink`,`/docs/chat`],[`routerLink`,`/docs/images`],[`routerLink`,`/docs/webhooks`],[`routerLink`,`/docs/rate-limits`],[`routerLink`,`/docs/errors`],[`routerLink`,`/signup`],[1,`font-medium`,`text-foreground`],[`appDocCode`,``],[`language`,`bash`,`filename`,`.env`,3,`code`],[`language`,`bash`,3,`code`],[`language`,`bash`,`filename`,`terminal`,3,`code`],[`language`,`typescript`,`filename`,`app/main.ts`,3,`code`],[`language`,`typescript`,`filename`,`app/stream.ts`,3,`code`]],template:function(i,D){i&1&&(ds(0,`app-doc-page`,0),Wm(1,`app-doc-h2`,1),ds(2,`app-doc-steps`),Mm(3,_,12,1,`ng-template`,2)(4,P,3,1,`ng-template`,3)(5,E,4,2,`ng-template`,4)(6,b,6,1,`ng-template`,5),Tu(),ds(7,`app-doc-callout`,6),y_(8,` Never expose `),ds(9,`code`),y_(10,`bk_live_…`),Tu(),y_(11,` keys in browser code or mobile apps. Call the API from your backend, or mint short-lived scoped tokens as described in `),ds(12,`a`,7),y_(13,`Authentication`),Tu(),y_(14,`. `),Tu(),Wm(15,`app-doc-h2`,8),ds(16,`p`,9),y_(17,` Explore the `),ds(18,`a`,10),y_(19,`Chat API`),Tu(),y_(20,` for tools and structured output, generate visuals with the `),ds(21,`a`,11),y_(22,`Image API`),Tu(),y_(23,`, or wire up `),ds(24,`a`,12),y_(25,`webhooks`),Tu(),y_(26,` to react to async jobs. When you're ready for production, review `),ds(27,`a`,13),y_(28,`rate limits`),Tu(),y_(29,` and `),ds(30,`a`,14),y_(31,`error handling`),Tu(),y_(32,`. `),Tu()())},dependencies:[Pt,Q,Z,U,J,X,Y,E$1,oe],encapsulation:2})};export{v as QuickstartPage};