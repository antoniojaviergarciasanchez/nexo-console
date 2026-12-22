const assert=require('node:assert/strict');
const model=require('../sensor-model.js');
const mapping={boardId:'sick1',port:7,measurement:'pump-a'};
const now=1800000000000;
const boards=[{board_id:'sick1',online:true,ports:[{port:7,sensor:'sensor7',status:0}]},{board_id:'sick2',online:true,ports:[{port:7,sensor:'other',status:4}]}];
assert.equal(model.locateSensor(boards,mapping).sensor,'sensor7');
assert.equal(model.diagnostic(boards,mapping,true).kind,'ok');
assert.equal(model.diagnostic(boards,mapping,false).kind,'offline');
assert.equal(model.diagnostic([{...boards[0],online:false}],mapping,true).kind,'offline');
assert.equal(model.diagnostic(boards,{...mapping,port:6},true).kind,'unknown');
assert.equal(model.diagnostic(boards,{...mapping,boardId:'sick2'},true).kind,'fault');
assert.equal(model.diagnostic(boards,{boardId:'',port:null},true).kind,'unassigned');
const series={measurement:'pump-a',sensors:[{port:7,board_id:'sick1',metrics:[{key:'v_RMS',unit:'mm/s',axes:[{axis:'X',last:0,last_time:now-5000},{axis:'Y',last:2.4,last_time:now-300000},{axis:'Z',last:null,last_time:null}]}]}]};
const sample=model.sample(series,mapping);
assert.ok(sample);
assert.equal(model.sample(series,{...mapping,measurement:'other'}),null);
assert.equal(model.sample(series,{...mapping,boardId:'sick2'}),null);
const tri=model.triad(sample,'v_RMS',now);
assert.equal(tri.axes.X.value,0); // zero is a valid measurement
assert.equal(tri.axes.X.fresh,true);
assert.equal(tri.axes.Y.fresh,false); // historical data is never called recent
assert.equal(tri.axes.Z.value,null); // missing axes are not converted to zero
assert.equal(model.triad(sample,'a_RMS',now).available,false);
assert.equal(model.duplicates([mapping,{...mapping,measurement:'other'}]),true);
assert.equal(model.duplicates([mapping,{...mapping,port:8}]),false);
console.log('18 comprobaciones del modelo de sensores: OK');
