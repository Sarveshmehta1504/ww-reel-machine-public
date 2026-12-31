import os
root=os.getcwd()
reader=app.createReader(os.path.abspath('art/beacon-source.png'))
writer=app.createWriter(os.path.join(root,'studio','beacon.png'))
writer.setScriptName('Beacon')
writer.getParam('formatType').setValue(0)
writer.connectInput(0,reader)
