# -*- coding: utf-8 -*-
# StereotaxiaLite version 21.0520
import os
import logging
import time
import ast   # for safe eval
from importlib import reload

from __main__ import qt, ctk, slicer, vtk
from slicer.ScriptedLoadableModule import *

from Resources import Russell_Brown_Machine
from Resources import utilities 
from Resources import fiducial_management 

reload(Russell_Brown_Machine)
reload(utilities)
reload(fiducial_management)


class StereotaxiaLite(ScriptedLoadableModule):
    """Uses ScriptedLoadableModule base class"""
    def __init__(self, parent):
        ScriptedLoadableModule.__init__(self, parent)
        self.parent.title = "StereotaxiaLite"
        self.parent.categories = ["Stereotaxia"]
        self.parent.dependencies = []
        self.parent.contributors = ["Dr. Miguel Ibanez; Dr. Dante Lovey; Dr. Lucas Vera; Dr. Elena Zema; Dr. Jorge Beninca."]
        self.parent.helpText = "This is Version 21.0315"
        self.parent.acknowledgementText = "This module calculates in the same plane of a tomographic slice, the 9 fiducials and the Target. Uses Russell Brown equations for 3D determination of an N localizer system of a Micromar stereotactic frame"

class StereotaxiaLiteWidget(ScriptedLoadableModuleWidget):
    """Uses ScriptedLoadableModuleWidget base class"""    
    def __init__(self, parent=None):
        ScriptedLoadableModuleWidget.__init__(self, parent)
        self.logic = registrationLogic()
        self.utils = utilities.util()
        self.manager = fiducial_management.management()
        self.machine = Russell_Brown_Machine.calculus()
        #self.frame = Russell_Brown_Machine.Micromar_Frame()
 
    def setup(self):
        ScriptedLoadableModuleWidget.setup(self)
        self.registration_button = ctk.ctkCollapsibleButton()
        self.registration_button.text = "Registration and Target calculation"
        self.registration_button.collapsed = False
        self.layout.addWidget(self.registration_button)
        self.grid1 = qt.QGridLayout(self.registration_button)
        self.results_button = ctk.ctkCollapsibleButton()
        self.results_button.text = "Results"
        self.results_button.collapsed = False
        self.layout.addWidget(self.results_button)
        self.grid2 = qt.QGridLayout(self.results_button)
        
        self.button1 = qt.QPushButton("Initialize")
        self.button05 = qt.QPushButton("Open DICOM")
        self.button2 = qt.QPushButton("Registration")
        self.button3 = qt.QPushButton("Target")
        self.button4 = qt.QPushButton("Entry")
        self.button5 = qt.QPushButton("Save Session")
        self.button6 = qt.QPushButton("Test")
        self.button7 = qt.QPushButton("N-Localizers    U P W A R D")
        
        self.label1 = qt.QLabel("")
        self.label1.setAlignment(qt.Qt.AlignCenter)
        self.label2 = qt.QLabel("")
        self.label3 = qt.QLabel("")
        self.label4 = qt.QLabel("")
        self.label5 = qt.QLabel("")
        
        self.line_edit = qt.QLineEdit("Output: ")
        self.text_edit = qt.QTextEdit("")
        self.text_edit.setMaximumSize(500, 200)

        self.grid1.addWidget(self.label1, 1, 0)
        self.grid1.addWidget(self.button05, 2, 0, 1, 2)
        #self.grid1.addWidget(self.button1, 3, 0)
        #self.grid1.addWidget(self.button7, 2, 0)
        self.grid1.addWidget(self.button2, 3, 0, 1, 2)
        self.grid1.addWidget(self.button3, 5, 0)
        self.grid1.addWidget(self.button4, 5, 1)
        self.grid1.addWidget(self.button5, 7, 0, 1, 2)
        #self.grid1.addWidget(self.line, 8, 0)
        #self.grid1.addWidget(self.line_edit, 8, 0)
        #self.grid1.addWidget(self.label3, 10, 0)
        #self.grid1.addWidget(self.label4, 11, 0)
        #self.grid1.addWidget(self.label5, 12, 0)
        self.grid1.addWidget(self.label2, 9, 0)
        self.grid2.addWidget(self.text_edit, 13, 0)
        
        self.layout.addStretch(1)   # Add vertical spacer
        #
        # connections with logic classes
        #
        self.button1.clicked.connect(lambda: self.button_selector("Initialize"))
        self.button05.clicked.connect(lambda: self.button_selector("DICOM"))
        self.button2.clicked.connect(lambda: self.button_selector("Registration"))
        self.button3.clicked.connect(lambda: self.button_selector("Target"))
        self.button4.clicked.connect(lambda: self.button_selector("Entry Point"))
        self.button5.clicked.connect(lambda: self.button_selector("Save"))
        self.button6.clicked.connect(lambda: self.button_selector("Tests"))
        #self.button7.clicked.connect(lambda: self.button_selector("N-Localizers"))

        ######################  Widget activity initialization ##############
        self.button_selector("Initialize")
        #######################################################################
 
    def button_selector(self, mode):
        if mode == "Save":
            self.logic.save()
            return

        self.clean_widget()
        self.logic.draw_path(False)
        
        if mode == "Initialize":
            slicer.mrmlScene.Clear(0)
            self.logic.setup_scene()
            
            ####
            #module = slicer.util.modulePath("Stereotaxia")
            #module_path = os.path.split(module)[0]
            #slicer.util.loadVolume(module_path + "/../CTHeadFrame.nrrd")
            ####
            
            self.logic.initialize_scene()  

        elif mode == "DICOM":
            print("load DICOM")
            slicer.util.selectModule("DICOM")
            
        
        elif mode == "N-Localizers":
            print(self.button7.text)
            #if self.button7.text == "N-Localizers   U P ward":
            #    self.button7.text = "N-Localizers   D O W N ward"
            #else:
            #    self.button7.text = "N-Localizers   U P ward"

        elif mode == "Registration":
            volume_node = self.utils.get_node_from_widget("Red")
            if volume_node == None:
                text = "ERROR: no volumes loaded"
                slicer.util.warningDisplay(text, windowTitle="Error", parent=None, standardButtons=None)
                return
            self.logic.initialize_scene()
            self.utils.change_window_level("Red", 100, 50)
            
            param = slicer.util.getNode("Param_data")
            self.mix_observer_4 = slicer.util.VTKObservationMixin()
            self.mix_observer_4.addObserver(param, vtk.vtkCommand.AnyEvent, self.update_widget)
            self.logic.get_9_fiducials_f()
        
        elif mode == "Target":
            self.logic.get_1_fiducial_target()
        
        elif mode == "Entry Point":
            self.logic.get_1_fiducial_entry()
        
    def clean_widget(self):
        self.text_edit.setPlainText("")

    def update_widget(self, param, event):
        print("came to callback update widget !!!!!!!!!!!")
        print(event)
        self.clean_widget()
        if param.GetParameter("Registered_flag") != "True":
            return
        self.text_edit.append("N-Localizers = " + param.GetParameter("UpOrDown_N_Localizers"))    
        self.text_edit.append("Target = " +  param.GetParameter("Target"))
        self.text_edit.append("Entry = " +  param.GetParameter("T_Entry"))
        self.text_edit.append("Trajectory = " + param.GetParameter("Path_length") + " mm.")
        self.text_edit.append("Alpha angle = " + param.GetParameter("Target_Alpha_Angle") )
        self.text_edit.append("Beta angle = " + param.GetParameter("Target_Beta_Angle") )
        
        #text = "Target = " + param.GetParameter("Target")
        #self.utils.print_layout_2D("Red", text, 2)
        #text = "Entry = " + param.GetParameter("T_Entry")
        #self.utils.print_layout_2D("Red", text, 7)  
        #text = "Alpha : " + param.GetParameter("Target_Alpha_Angle")
        #text = text + ",  Beta : "+ param.GetParameter("Target_Beta_Angle") 
        #text = text + ", length : " + param.GetParameter("Path_length")
        #self.utils.print_layout_2D("Red", text, 3)


class registrationLogic(ScriptedLoadableModuleLogic):
    """This class implements all the registration 
    and calculation computations required by the module"""
    def __init__(self):
        self.utils = utilities.util()
        self.manager = fiducial_management.management()
        self.machine = Russell_Brown_Machine.calculus()
         
        self.module = slicer.util.modulePath("Stereotaxia")
        self.root_path = slicer.mrmlScene.GetRootDirectory()
        self.module_path = os.path.split(self.module)[0]
        self.archive_path = self.module_path + "/Archive"
        self.scene_path = self.module_path + "/Resources/Frame_Space/_Frame_Scene.mrml"

    def setup_scene(self):
        print("------------------------------------------------")
        print("            Opening a Scene")
        print("------------------------------------------------")
        print("root path: ", self.root_path)
        print("module: ", self.module)
        print("module path:", self.module_path)
        print("scene in use: ", self.scene_path)
        self.utils.generate_node("vtkMRMLScriptedModuleNode", "Param_data")
        slicer.app.layoutManager().setLayout(6)  # red panel
              
    def initialize_scene(self):
        print("------------------------------------------------")
        print("       Generate nodes in an already open Scene")
        print("------------------------------------------------")
        
        #             center the volume and approximate to zero
        #print("The working volume is = ", volume_node.GetName())
        #print("the volume origin is =")
        #print(volume_node.GetOrigin())
        #self.utils.modify_volume_origin(volume_node, [100,100,-100])
        
        self.utils.generate_node("vtkMRMLLinearTransformNode", "Volume_Corrector_Transform")
        self.utils.center_widget_node("Red")
        
        self.utils.delete_nodes_by_class("vtkMRMLMarkupsFiducialNode")
        self.utils.delete_nodes_by_class("vtkMRMLMarkupsLineNode")
        #self.utils.print_layout_2D("Red", "", 0)
        
        param = slicer.util.getNode("Param_data")
        param.SetParameter("UpOrDown_N_Localizers", str("UP"))
        param.SetParameter("Target", str([0.0, 0.0, 0.0]))
        param.SetParameter("T_Entry", str([0.0, 0.0, 0.0]))
        param.SetParameter("Registered_flag", "False")    
    
    def get_9_fiducials_f(self):
        print("came to 9 fiducials marking")
        volume_node = self.utils.get_node_from_widget("Red")
        param = slicer.util.getNode("Param_data")
        param.SetParameter("Patient_Name", volume_node.GetName())
        transform = self.utils.generate_node("vtkMRMLLinearTransformNode", "Volume_Corrector_Transform")
        volume_node.SetAndObserveTransformNodeID(transform.GetID())
    
        self.manager.module_path = self.module_path  
        self.manager.initialize_node("Target")
        self.manager.initialize_node("Entry")
        fiducial_node = self.manager.initialize_node("f")
        fiducial_node.SetAndObserveTransformNodeID(transform.GetID())
        
        fiducial_node.GetDisplayNode().SetGlyphType(1)
        fiducial_node.GetDisplayNode().SetSelectedColor(0.0, 1.0, 0.0)
        fiducial_node.GetDisplayNode().SetActiveColor(1.0, 0.0, 0.0)
            
        self.mix_observer_1 = slicer.util.VTKObservationMixin()
        self.mix_observer_1.addObserver(fiducial_node, vtk.vtkCommand.UserEvent, self.main)
        self.manager.mark_fiducials("f", 9)
            
    def get_1_fiducial_target(self):
        print("came to 1 Target marking")
        param = slicer.util.getNode("Param_data")
        if param.GetParameter("Registered_flag") != "True":
            text = "  Error: cannot mark the Target without registering first!!!   "
            slicer.util.warningDisplay(text, windowTitle="Error", parent=None, standardButtons=None)
            return
        fiducial_node = self.manager.initialize_node("Target")
        fiducial_node.GetDisplayNode().SetGlyphType(2)
        fiducial_node.GetDisplayNode().SetSelectedColor(1.0, 1.0, 0.0)
        fiducial_node.GetDisplayNode().SetActiveColor(1.0, 1.0, 0.0)
        
        self.mix_observer_1 = slicer.util.VTKObservationMixin()
        self.mix_observer_1.addObserver(fiducial_node, vtk.vtkCommand.UserEvent, self.main)
        self.manager.mark_fiducials("Target", 1)

    def get_1_fiducial_entry(self):
        print("came to 1 Entry marking")
        param = slicer.util.getNode("Param_data")
        if param.GetParameter("Registered_flag") != "True":
            text = "  Error: cannot mark the Entry without registering first!!!   "
            slicer.util.warningDisplay(text, windowTitle="Error", parent=None, standardButtons=None)
            return
        fiducial_node = self.manager.initialize_node("Entry")
        fiducial_node.GetDisplayNode().SetGlyphType(2)
        fiducial_node.GetDisplayNode().SetSelectedColor(1.0, 1.0, 0.0)
        fiducial_node.GetDisplayNode().SetActiveColor(1.0, 1.0, 0.0)
        
        self.mix_observer_1 = slicer.util.VTKObservationMixin()
        self.mix_observer_1.addObserver(fiducial_node, vtk.vtkCommand.UserEvent, self.main)
        self.manager.mark_fiducials("Entry", 1)

    def main(self, obj, event):  # main MAIN function for fiducials processing
        print("came to callback main from :", type(obj), event)
        if event != "UserEvent":
            text = "Not coming to MAIN from where it should !" + str(event)
            slicer.util.warningDisplay(text, windowTitle="Error", parent=None, standardButtons=None, **kwargs)
            return
        
        self.mix_observer_1.removeObservers()      
        param = slicer.util.getNode("Param_data")
        #
        #     REGISTRATION procedure
        #
        if self.manager.node_name == "f":
            fiducial_node = slicer.util.getNode(self.manager.node_name)
            ct_fiducials = self.manager.read_fiducials(fiducial_node)
            rb_matrix = self.machine.Russell_Brown_equations(ct_fiducials)
            array_m_rb = slicer.util.arrayFromVTKMatrix(rb_matrix).tolist()
            fiducials_3d = self.machine.multiply_point_list(ct_fiducials, rb_matrix)
         
            matrix_4x4 = self.machine.ICP_analysis(ct_fiducials, fiducials_3d)
            transform = self.machine.landmarks_analysis(ct_fiducials, fiducials_3d)
            array_m_3d = slicer.util.arrayFromVTKMatrix(rb_matrix).tolist()

            
            node = slicer.util.getNode("Volume_Corrector_Transform")
            node.SetAndObserveTransformToParent(transform)
            self.utils.center_widget_node("Red")
            param.SetParameter("CT_Fiducials", str(self.utils.round_point_list(ct_fiducials, 2)))
            param.SetParameter("Array_Matrix_RB", str(array_m_rb))
            param.SetParameter("Registered_flag", "True")
            param.SetParameter("Fiducials_3D", str(self.utils.round_point_list(fiducials_3d, 2)))
            param.SetParameter("Array_Matrix_3D", str(array_m_3d))
            param.SetParameter("Target", str([0.0, 0.0, 0.0]))
            param.SetParameter("T_Entry", str([0.0, 0.0, 0.0]))
            #param.SetParameter("Transform_Position", str(self.utils.round(transform.GetPosition(), 2)))
            #param.SetParameter("Transform_Orientation", str(self.utils.round(transform.GetOrientation(), 2)))

            print("CT_Fiducials = " + param.GetParameter("CT_Fiducials"))
            print("Matrix_RB = ", rb_matrix)
            print("4x4 Matrix = ", transform)
            #print("Position= ", param.GetParameter("Transform_Position" ))
            #print("Orientation= ", param.GetParameter("Transform_Orientation"))
            print("Registered_flag = ", param.GetParameter("Registered_flag"))

        elif self.manager.node_name == "Target":   # Target procedure
            fiducial_node = slicer.util.getNode(self.manager.node_name)
            target = self.manager.read_fiducials(fiducial_node)[0]  # take the first element
            param.SetParameter("Target", str(self.utils.round(target, 1)))
            self.draw_path(True)
            
            text = "Target = " + param.GetParameter("Target")
            fiducial_node.SetNthMarkupLabel(0, text)
            #self.utils.print_layout_2D("Red", text, 2)
            print()
            print("-------------------------------------------")
            print(text)
            print("-------------------------------------------")
            
        elif self.manager.node_name == "Entry":   # Entry procedure
            fiducial_node = slicer.util.getNode(self.manager.node_name)
            entry = self.manager.read_fiducials(fiducial_node)[0]  # take the first element
            param.SetParameter("T_Entry", str(self.utils.round(entry, 1)))
            self.draw_path(True)    

            text = "Entry = " + param.GetParameter("T_Entry")
            fiducial_node.SetNthMarkupLabel(0, text)
            #self.utils.print_layout_2D("Red", text, 7)
            print()
            print("-------------------------------------------")
            print(text)
            print("-------------------------------------------")

    def draw_path(self, mode):
        print("came to draw path")
        if mode == False:
            self.utils.delete_node("Path")
            return

        param = slicer.util.getNode("Param_data")
        target = ast.literal_eval(param.GetParameter("Target"))
        entry = ast.literal_eval(param.GetParameter("T_Entry"))
        
        if entry[2] == 0 or target[2] == 0:
            return
        if entry == target:
            return
        if (entry[0]>=0) != (target[0]>=0):   #(a>0) == (b>0)  
            text = "WARNING: the PATH crosses the midline!  "
            slicer.util.warningDisplay(text, windowTitle="Error", parent=None, standardButtons=None)
        if entry[0] >= 0:
            param.SetParameter("Target_Left_Right_flag", str(True))
        else:
            param.SetParameter("Target_Left_Right_flag", str(False))
        
        alpha, beta = self.utils.calculate_angles(entry, target)
        path_length = self.utils.draw_line(entry, target)
        
        param.SetParameter("Path_length", str(round(path_length, 2)))
        param.SetParameter("Target_Alpha_Angle", str(round(alpha, 2)))
        param.SetParameter("Target_Beta_Angle", str(round(beta, 2)))
        
        print("Alpha_angle = ", param.GetParameter("Target_Alpha_Angle"), "degrees.")  #lateral plane
        print("Beta_angle = ", param.GetParameter("Target_Beta_Angle"), "degrees.") # frontal plane 
        print("path length = ", param.GetParameter("Path_length"), "mm.")

    def save(self):
        print("came to save")
        # Create a new directory where the scene will be saved into
        ref_time = time.strftime("%Y%m%d-%H%M%S")
        scene_save_directory = self.module_path + "/Archive/Scene_" + ref_time
        if not os.access(scene_save_directory, os.F_OK):
            os.makedirs(scene_save_directory)
        # Save the scene
        if slicer.app.applicationLogic().SaveSceneToSlicerDataBundleDirectory(scene_save_directory, None):
            logging.info("Scene saved to: {0}".format(scene_save_directory))
        else:
            logging.error("Scene saving failed")
        
        # Save the parameters
        param = slicer.util.getNode("Param_data")
        param.SetParameter("Time_Reference", ref_time)
        dictio = {}
        for item in param.GetParameterNames():
            dictio[item] = param.GetParameter(item)
        import json
        #json.dump(dictio, scene_save_directory + "/parameters.json")   
        js = json.dumps(dictio)
        # Open new json file if not exist it will create
        fp = open(scene_save_directory + "/Parameters_" + ref_time + ".json", 'a')
        # write to json file
        fp.write(js)
        # close the connection
        fp.close()

    