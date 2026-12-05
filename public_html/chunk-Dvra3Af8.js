import{a as Q,c as X,d as ae,f as ee,h as te,l as Y,n as G,o as U,p as ne,r as J,u as Z}from"./chunk-_FYf794d.js?v=bk3";import"./chunk-BOIvMVCR.js?v=bk3";import{$n as vy,F as $m,Ht as Wm,Mn as mC,bt as O_,ft as MT,jt as Tu,lr as y_,n as Pt,yn as ds}from"./main-HYJO72LW.js?v=bk3";var _=()=>[`Parameter`,`Type`,`Description`];var C=()=>[`Model`,`Context`,`Best for`,`Credits / 1K tokens`];var P={curl:`curl https://api.bkai.org/v1/chat/completions \\
  -H "Authorization: Bearer $BK_AI_API_KEY" \\
  -H "Content-Type: application/json" \\
  -d '{
    "model": "bk-ai-v4",
    "messages": [
      { "role": "system", "content": "You are a concise support agent." },
      { "role": "user", "content": "How do credits roll over?" }
    ],
    "temperature": 0.4,
    "max_tokens": 600
  }'`,chat:`const completion = await client.chat.completions.create({
  model: "bk-ai-v4",
  messages: [
    { role: "system", content: "You are a concise support agent." },
    { role: "user", content: "How do credits roll over?" },
  ],
  temperature: 0.4,
  max_tokens: 600,
});

console.log(completion.choices[0].message.content);
console.log(completion.usage); // { input_tokens, output_tokens, credits }`,stream:`const stream = await client.chat.completions.create({
  model: "router/auto",
  messages: [{ role: "user", content: "Summarize this ticket thread." }],
  stream: true,
});

for await (const chunk of stream) {
  process.stdout.write(chunk.choices[0]?.delta?.content ?? "");
}`,tools:`const completion = await client.chat.completions.create({
  model: "bk-ai-v4",
  messages,
  tools: [
    {
      type: "function",
      function: {
        name: "get_invoice",
        description: "Fetch an invoice by ID",
        parameters: {
          type: "object",
          properties: { invoice_id: { type: "string" } },
          required: ["invoice_id"],
        },
      },
    },
  ],
});

const call = completion.choices[0].message.tool_calls?.[0];
// -> { id, function: { name: "get_invoice", arguments: '{"invoice_id":"inv_231"}' } }`};var b=class m{code=P;jsonSchema=`{ "type": "json_schema" }`;static ɵfac=function(l){return new(l||m)};static ɵcmp=mC({type:m,selectors:[[`app-chat-api-page`]],hostAttrs:[1,`contents`],decls:189,vars:9,consts:[[`heading`,`Chat API`,`description`,`One endpoint for every conversational model on the platform — with streaming, tool calling, structured JSON output and optional persistent memory.`],[`heading`,`Create a completion`],[`method`,`POST`,`path`,`/v1/chat/completions`],[`appDocP`,``],[`language`,`bash`,`filename`,`terminal`,3,`code`],[`language`,`typescript`,`filename`,`app/chat.ts`,3,`code`],[`heading`,`Request parameters`],[3,`headers`],[`appDocRow`,``],[`appDocCell`,``],[`appDocCode`,``],[`heading`,`Streaming`],[`language`,`typescript`,`filename`,`app/stream.ts`,3,`code`],[`heading`,`Tool calling`],[`language`,`typescript`,`filename`,`app/tools.ts`,3,`code`],[`heading`,`Available models`],[`type`,`info`],[`routerLink`,`/docs/rate-limits`],[`routerLink`,`/docs/errors`]],template:function(l,r){l&1&&(ds(0,`app-doc-page`,0),Wm(1,`app-doc-h2`,1)(2,`app-doc-endpoint`,2),ds(3,`p`,3),y_(4,` Send a list of messages and receive the assistant's reply. The request shape is identical across all models, so switching models is a one-line change. `),Tu(),Wm(5,`app-doc-code`,4)(6,`app-doc-code`,5)(7,`app-doc-h3`,6),ds(8,`app-doc-table`,7)(9,`tr`,8)(10,`td`,9)(11,`code`,10),y_(12,`model`),Tu()(),ds(13,`td`,9),y_(14,`string · required`),Tu(),ds(15,`td`,9),y_(16,` Model ID, e.g. `),ds(17,`code`,10),y_(18,`bk-ai-v4`),Tu(),y_(19,` or `),ds(20,`code`,10),y_(21,`router/auto`),Tu(),y_(22,` for smart routing. `),Tu()(),ds(23,`tr`,8)(24,`td`,9)(25,`code`,10),y_(26,`messages`),Tu()(),ds(27,`td`,9),y_(28,`array · required`),Tu(),ds(29,`td`,9),y_(30,` Conversation history. Roles: `),ds(31,`code`,10),y_(32,`system`),Tu(),y_(33,`, `),ds(34,`code`,10),y_(35,`user`),Tu(),y_(36,`, `),ds(37,`code`,10),y_(38,`assistant`),Tu(),y_(39,`, `),ds(40,`code`,10),y_(41,`tool`),Tu(),y_(42,`. `),Tu()(),ds(43,`tr`,8)(44,`td`,9)(45,`code`,10),y_(46,`stream`),Tu()(),ds(47,`td`,9),y_(48,`boolean · default false`),Tu(),ds(49,`td`,9),y_(50,`Stream tokens as server-sent events instead of a single response.`),Tu()(),ds(51,`tr`,8)(52,`td`,9)(53,`code`,10),y_(54,`temperature`),Tu()(),ds(55,`td`,9),y_(56,`number · 0–2 · default 0.7`),Tu(),ds(57,`td`,9),y_(58,`Higher values increase creativity; lower values increase determinism.`),Tu()(),ds(59,`tr`,8)(60,`td`,9)(61,`code`,10),y_(62,`max_tokens`),Tu()(),ds(63,`td`,9),y_(64,`integer`),Tu(),ds(65,`td`,9),y_(66,`Hard cap on generated tokens. Defaults to the model maximum.`),Tu()(),ds(67,`tr`,8)(68,`td`,9)(69,`code`,10),y_(70,`tools`),Tu()(),ds(71,`td`,9),y_(72,`array`),Tu(),ds(73,`td`,9),y_(74,`JSON-schema tool definitions the model may call.`),Tu()(),ds(75,`tr`,8)(76,`td`,9)(77,`code`,10),y_(78,`response_format`),Tu()(),ds(79,`td`,9),y_(80,`object`),Tu(),ds(81,`td`,9),y_(82,` Set `),ds(83,`code`,10),y_(84),Tu(),y_(85,` with a schema for guaranteed structured output. `),Tu()(),ds(86,`tr`,8)(87,`td`,9)(88,`code`,10),y_(89,`memory_id`),Tu()(),ds(90,`td`,9),y_(91,`string`),Tu(),ds(92,`td`,9),y_(93,`Attach a persistent memory store so context survives across sessions.`),Tu()(),ds(94,`tr`,8)(95,`td`,9)(96,`code`,10),y_(97,`metadata`),Tu()(),ds(98,`td`,9),y_(99,`object`),Tu(),ds(100,`td`,9),y_(101,`Up to 16 key-value pairs echoed back in webhooks and the audit log.`),Tu()()(),Wm(102,`app-doc-h2`,11),ds(103,`p`,3),y_(104,` With `),ds(105,`code`,10),y_(106,`stream: true`),Tu(),y_(107,` the endpoint returns `),ds(108,`code`,10),y_(109,`text/event-stream`),Tu(),y_(110,` chunks. The final event is `),ds(111,`code`,10),y_(112,`[DONE]`),Tu(),y_(113,` and includes usage totals on the preceding chunk. `),Tu(),Wm(114,`app-doc-code`,12)(115,`app-doc-h2`,13),ds(116,`p`,3),y_(117,` Describe functions with JSON Schema and the model will return a `),ds(118,`code`,10),y_(119,`tool_calls`),Tu(),y_(120,` array when it wants to use one. Execute the call on your side, then append the result as a `),ds(121,`code`,10),y_(122,`tool`),Tu(),y_(123,` message and continue the loop. `),Tu(),Wm(124,`app-doc-code`,14)(125,`app-doc-h2`,15),ds(126,`app-doc-table`,7)(127,`tr`,8)(128,`td`,9)(129,`code`,10),y_(130,`bk-ai-v4`),Tu()(),ds(131,`td`,9),y_(132,`200K`),Tu(),ds(133,`td`,9),y_(134,`Flagship quality, tools and reasoning`),Tu(),ds(135,`td`,9),y_(136,`1.0`),Tu()(),ds(137,`tr`,8)(138,`td`,9)(139,`code`,10),y_(140,`bk-ai-mini`),Tu()(),ds(141,`td`,9),y_(142,`128K`),Tu(),ds(143,`td`,9),y_(144,`High-volume, latency-sensitive workloads`),Tu(),ds(145,`td`,9),y_(146,`0.25`),Tu()(),ds(147,`tr`,8)(148,`td`,9)(149,`code`,10),y_(150,`router/auto`),Tu()(),ds(151,`td`,9),y_(152,`varies`),Tu(),ds(153,`td`,9),y_(154,`Smart routing to the best model per request`),Tu(),ds(155,`td`,9),y_(156,`metered by routed model`),Tu()(),ds(157,`tr`,8)(158,`td`,9)(159,`code`,10),y_(160,`openai/gpt-4o`),Tu()(),ds(161,`td`,9),y_(162,`128K`),Tu(),ds(163,`td`,9),y_(164,`Frontier model via unified API`),Tu(),ds(165,`td`,9),y_(166,`2.0`),Tu()(),ds(167,`tr`,8)(168,`td`,9)(169,`code`,10),y_(170,`anthropic/claude-4-sonnet`),Tu()(),ds(171,`td`,9),y_(172,`200K`),Tu(),ds(173,`td`,9),y_(174,`Long-context analysis and writing`),Tu(),ds(175,`td`,9),y_(176,`1.8`),Tu()()(),ds(177,`app-doc-callout`,16)(178,`code`),y_(179,`router/auto`),Tu(),y_(180,` requires a Pro plan or above. It routes each request based on prompt complexity, latency targets and your monthly budget — teams typically save 40–60% on credits with no quality loss. `),Tu(),ds(181,`p`,3),y_(182,` See also: `),ds(183,`a`,17),y_(184,`rate limits`),Tu(),y_(185,` for throughput per plan, and `),ds(186,`a`,18),y_(187,`errors`),Tu(),y_(188,` for retry guidance. `),Tu()()),l&2&&(MT(5),$m(`code`,r.code.curl),MT(),$m(`code`,r.code.chat),MT(2),$m(`headers`,O_(7,_)),MT(76),vy(r.jsonSchema),MT(30),$m(`code`,r.code.stream),MT(10),$m(`code`,r.code.tools),MT(2),$m(`headers`,O_(8,C)))},dependencies:[Pt,Q,Z,G,U,J,X,Y,ee,te,ne,ae],encapsulation:2})};export{b as ChatApiPage};