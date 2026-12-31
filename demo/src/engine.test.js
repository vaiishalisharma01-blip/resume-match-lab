import test from 'node:test';
import assert from 'node:assert/strict';
import {analyze,contains} from './engine.js';
test('matches aliases without matching Java inside JavaScript',()=>{const r=analyze('React.js Python Postgres JavaScript','Python React PostgreSQL Java');assert.equal(r.coverage,75);assert.deepEqual(r.missing,['Java'])});
test('no supported terms yields null',()=>assert.equal(analyze('Python','Excellent teammate').coverage,null));
test('repeated keywords are counted once',()=>assert.equal(analyze('Python','Python Python Docker').required_count,2));
test('C++ and C# are distinct',()=>{assert.equal(contains('C++','c++'),true);assert.equal(contains('C++','c#'),false)});
test('validates input',()=>assert.throws(()=>analyze('','Python')));
test('recognizes headings and email',()=>{const r=analyze('Skills\nPython\nEducation\nUniversity\nhello@example.com','Python');assert.equal(r.checklist[1].present,true);assert.equal(r.checklist[4].present,true)});
