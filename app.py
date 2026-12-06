from flask import Flask,request,jsonify,send_from_directory
import sqlite3,os,time,secrets
app=Flask(__name__)
DB=os.getenv('DB_PATH','tracking.db')
def db():
 c=sqlite3.connect(DB);c.execute('create table if not exists trucks(reg text primary key, token text, lat real, lon real, updated real)');return c
@app.get('/')
def home():return send_from_directory('.', 'index.html')
@app.post('/register')
def register():
 reg=request.json['reg'].strip().upper(); c=db();token=secrets.token_urlsafe(24);c.execute('insert or ignore into trucks(reg,token) values(?,?)',(reg,token));token=c.execute('select token from trucks where reg=?',(reg,)).fetchone()[0];c.commit();c.close();return jsonify(token=token)
@app.post('/gps/<token>')
def gps(token):
 d=request.json;c=db();r=c.execute('update trucks set lat=?,lon=?,updated=? where token=?',(float(d['lat']),float(d['lon']),time.time(),token));c.commit();c.close();return jsonify(ok=bool(r.rowcount))
@app.get('/positions')
def positions():
 c=db();r=c.execute('select reg,lat,lon,updated from trucks where lat is not null').fetchall();c.close();return jsonify(r)
@app.get('/driver/<token>')
def driver(token):return '''<meta name="viewport" content="width=device-width"><h2>ZF Driver GPS</h2><button onclick="start()">Start sharing location</button><button onclick="navigator.geolocation.clearWatch(w);s.textContent='Stopped'">Stop</button><p id=s></p><script>let w;function start(){if(w!==undefined)navigator.geolocation.clearWatch(w);w=navigator.geolocation.watchPosition(async p=>{try{let r=await fetch('/gps/'''+token+'''',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({lat:p.coords.latitude,lon:p.coords.longitude})});s.textContent=(await r.json()).ok?'Location shared '+new Date().toLocaleTimeString():'Invalid link'}catch(e){s.textContent=e.message}},e=>s.textContent=e.message,{enableHighAccuracy:true})}</script>'''
