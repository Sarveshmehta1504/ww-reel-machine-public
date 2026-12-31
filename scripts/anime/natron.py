# Pass to NatronRenderer from the anime folder. The reader/writer form a contact
# proof of the original camera-negative keyframe, for checking color in Natron.
import os
folder=os.getcwd()
reader=app.createReader(os.path.join(folder,'proof','4.750.jpg'))
reader.setScriptName('Courier')
writer=app.createWriter(os.path.join(folder,'handoff','Courier.png'))
writer.setScriptName('Print')
writer.getParam('formatType').setValue(0)
writer.connectInput(0,reader)
