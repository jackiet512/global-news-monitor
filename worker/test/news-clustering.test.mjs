import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

const source = await readFile(new URL("../src/index.js", import.meta.url), "utf8");
const { default: worker } = await import("data:text/javascript;base64," + Buffer.from(source).toString("base64"));
const at = "2026-12-17T09:00:00+08:00";
function row(i,title,atOverride=at) {
 return {fingerprint:i.toString(16).padStart(64,"0"),title,source_name:"Source "+i,url:`https://example.org/${i}`,
 category:"国际政治",published_at:atOverride,collected_at:atOverride};
}
function db(rows) {
 return {prepare(){return {bind(){return this},async run(){},async all(){return {results:rows}}}}};
}
async function api(rows) {
 const r=await worker.fetch(new Request("https://example.org/api/news?date=2026-12-17"),{DB:db(rows)});
 assert.equal(r.status,200);
 return (await r.json()).items;
}
test("related Chinese headlines merge and retain original sources",async()=>{
 const items=await api([row(1,"冬季寒冷天气造成严重交通中断"),row(2,"冬季寒冷天气导致严重交通中断"),row(3,"Different English story")]);
 assert.equal(items.length,2);
 assert.equal(items.find(x=>x.source_count===2).related_sources.length,1);
});
test("different country or multiple days apart stays separate",async()=>{
 const items=await api([row(1,"中国发布经济增长报告"),row(2,"美国发布经济增长报告"),
 row(3,"中国发布经济增长报告","2026-12-12T09:00:00+08:00")]);
 assert.equal(items.length,3);
});
test("a full read batch does not drop all articles",async()=>{
 const items=await api(Array.from({length:250},(_,i)=>row(i,`港口运输延误造成供应链中断 ${i}`)));
 assert.equal(items.length,1);
 assert.equal(items[0].source_count,250);
});
