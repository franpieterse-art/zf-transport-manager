from flask import Flask,request,jsonify,send_from_directory
import sqlite3,os,time,secrets,math
app=Flask(__name__)
DB=os.getenv('DB_PATH','tracking.db')
def db():
 c=sqlite3.connect(DB);c.execute('create table if not exists trucks(reg text primary key, token text, lat real, lon real, updated real)');c.execute("create table if not exists samples(reg text, lat real, lon real, ts real, speed real)");return c
@app.get('/')
def home():return send_from_directory('.', 'index.html')
@app.post('/register')
def register():
 reg=request.json['reg'].strip().upper(); c=db();token=secrets.token_urlsafe(24);c.execute('insert or ignore into trucks(reg,token) values(?,?)',(reg,token));token=c.execute('select token from trucks where reg=?',(reg,)).fetchone()[0];c.commit();c.close();return jsonify(token=token)
@app.post('/gps/<token>')
def gps(token):
 d=request.json;c=db();now=time.time();row=c.execute('select reg from trucks where token=?',(token,)).fetchone()
 if not row:c.close();return jsonify(ok=False),404
 lat,lon=float(d['lat']),float(d['lon']);speed=d.get('speed');speed=float(speed)*3.6 if speed is not None else None
 if speed is not None and (not math.isfinite(speed) or speed<0):speed=None
 c.execute('update trucks set lat=?,lon=?,updated=? where token=?',(lat,lon,now,token));c.execute('insert into samples values(?,?,?,?,?)',(row[0],lat,lon,now,speed));c.commit();c.close();return jsonify(ok=True)
@app.get('/fleet')
def fleet():
 c=db();r=c.execute('select reg from trucks order by reg').fetchall();c.close();return jsonify([x[0] for x in r])
@app.get('/report/<path:reg>')
def report(reg):
 c=db();rows=c.execute('select lat,lon,ts,speed from samples where reg=? and ts>=? order by ts',(reg,time.time()-86400)).fetchall();c.close();return jsonify(rows)

@app.get('/positions')
def positions():
 c=db();r=c.execute('select reg,lat,lon,updated from trucks where lat is not null').fetchall();c.close();return jsonify(r)
@app.get('/driver/<token>')
def driver(token):return '''<meta name="viewport" content="width=device-width"><h2>Off Site Trade (Pty) Ltd TRANSPORT – Driver GPS</h2><button onclick="start()">Start sharing location</button><button onclick="navigator.geolocation.clearWatch(w);s.textContent='Stopped'">Stop</button><p id=s></p><script>let w;function start(){if(w!==undefined)navigator.geolocation.clearWatch(w);w=navigator.geolocation.watchPosition(async p=>{try{let r=await fetch('/gps/'''+token+'''',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({lat:p.coords.latitude,lon:p.coords.longitude,speed:p.coords.speed})});s.textContent=(await r.json()).ok?'Location shared '+new Date().toLocaleTimeString():'Invalid link'}catch(e){s.textContent=e.message}},e=>s.textContent=e.message,{enableHighAccuracy:true})}</script>'''
