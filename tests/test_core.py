import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from core import classify_package, analyse_file

def pkg(**kw):
    base = {"name": "x", "main": "index.js",
            "peerDependencies": {"react": "^18"}}
    base.update(kw); return base

CASES = [
 # (name, pkg, files, expected class)
 ("a1-hook-jsx", pkg(), {"index.js": "import {useState} from 'react'; import {jsx} from 'react/jsx-runtime'; export const C=()=>{const [a]=useState(0); return jsx('div',{});};"}, "A1"),
 ("a1-createcontext", pkg(), {"index.js": "import {createContext} from 'react'; export const Ctx=createContext(null);"}, "A1"),
 ("a1-class", pkg(), {"index.js": "import {Component} from 'react'; export class C extends Component { render(){return null;} }"}, "A1"),
 ("a1-class-ns", pkg(), {"index.js": "import React from 'react'; export class C extends React.PureComponent {}"}, "A1"),
 ("a1-cjs", pkg(), {"index.js": "const {useEffect}=require('react'); const React=require('react'); module.exports=()=>{useEffect(()=>{}); return React.createElement('div');};"}, "A1"),
 ("a1-reexport-chain", pkg(), {"index.js": "export * from './comp.js';", "comp.js": "import {useState} from 'react'; import {jsx} from 'react/jsx-runtime'; export const C=()=>{useState(0); return jsx('i',{});};"}, "A1"),
 ("a1-raw-jsx", pkg(main="index.jsx"), {"index.jsx": "import {useState} from 'react'; export const C=()=>{useState(0); return <Widget/>;};"}, "A1"),
 ("a2-pure-hook", pkg(), {"index.js": "import {useState,useEffect} from 'react'; export function useThing(){const [a]=useState(0); useEffect(()=>{}); return a;}"}, "A2"),
 ("b1-use-client", pkg(), {"index.js": "'use client'; import {useState} from 'react'; import {jsx} from 'react/jsx-runtime'; export const C=()=>{useState(0); return jsx('i',{});};"}, "B1"),
 ("b1-boundary-child", pkg(), {"index.js": "export * from './client.js';", "client.js": "'use client'; import {useState} from 'react'; import {jsx} from 'react/jsx-runtime'; export const C=()=>{useState(0); return jsx('i',{});};"}, "negative"),
 ("b2-react-server", pkg(exports={".": {"react-server": "./server.js", "default": "./index.js"}}),
   {"index.js": "import {useState} from 'react'; import {jsx} from 'react/jsx-runtime'; export const C=()=>{useState(0); return jsx('i',{});};",
    "server.js": "export const C=()=>null;"}, "B2"),
 ("a1-rs-same-file", pkg(exports={".": {"react-server": "./index.js", "default": "./index.js"}}),
   {"index.js": "import {useState} from 'react'; import {jsx} from 'react/jsx-runtime'; export const C=()=>{useState(0); return jsx('i',{});};"}, "A1"),
 ("neg-utility", pkg(), {"index.js": "export const add=(a,b)=>a+b;"}, "negative"),
 ("neg-use-id-only", pkg(), {"index.js": "import {useId} from 'react'; import {jsx} from 'react/jsx-runtime'; export const C=()=>{useId(); return jsx('i',{});};"}, "negative"),
 ("neg-forwardref-diag", pkg(), {"index.js": "import {forwardRef} from 'react'; import {jsx} from 'react/jsx-runtime'; export const C=forwardRef((p,r)=>jsx('i',{}));"}, "negative"),
 ("neg-hook-in-string", pkg(), {"index.js": "export const s='useState() createContext()'; // useEffect\n"}, "negative"),
 ("neg-unbound-hook-name", pkg(), {"index.js": "import {jsx} from 'react/jsx-runtime'; const useState=()=>0; export const C=()=>{useState(); return jsx('i',{});};"}, "negative"),
 ("a1-misplaced-directive", pkg(), {"index.js": "import {useState} from 'react'; 'use client'; import {jsx} from 'react/jsx-runtime'; export const C=()=>{useState(0); return jsx('i',{});};"}, "A1"),
 ("a2-namespace", pkg(), {"index.js": "import * as React from 'react'; export const useX=()=>React.useMemo(()=>1,[]);"}, "A2"),
 ("neg-server-action", pkg(), {"index.js": "'use server'; export async function act(){ return 1; }"}, "negative"),
]

def test_calibration_20():
    assert len(CASES) == 20
    for name, p, files, expected in CASES:
        got = classify_package(p, files)["class"]
        assert got == expected, f"{name}: got {got}, want {expected}"

def test_misplaced_flag():
    r = classify_package(pkg(), {"index.js": "import {useState} from 'react'; 'use client'; export const C=()=>useState(0);"})
    assert r["misplaced_use_client"] is True

def test_diag_apis_recorded():
    r = classify_package(pkg(), {"index.js": "import {memo} from 'react'; export const C=memo(()=>null);"})
    assert r["diag_apis"] == ["memo"] and r["class"] == "negative"

if __name__ == "__main__":
    test_calibration_20(); test_misplaced_flag(); test_diag_apis_recorded()
    print("calibration 20/20 PASS")
