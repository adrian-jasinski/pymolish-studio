#pragma once

// WebGL 2 (Emscripten) has no fixed-function or immediate-mode GL. These
// names go to stand-ins in WebGLStubs.cpp that do nothing and say so once,
// or pass on only what WebGL 2 accepts: an enum it does not know leaves
// GL_INVALID_ENUM, which the next CheckGLErrorOK takes for its own failure.
// Must come before <GL/gl.h>, which then declares the renamed functions.

#define glAccum pymol_glAccum
#define glAlphaFunc pymol_glAlphaFunc
#define glBegin pymol_glBegin
#define glBitmap pymol_glBitmap
#define glClearAccum pymol_glClearAccum
#define glColor3f pymol_glColor3f
#define glColor3fv pymol_glColor3fv
#define glColor4f pymol_glColor4f
#define glColor4fv pymol_glColor4fv
#define glColor4ub pymol_glColor4ub
#define glColor4ubv pymol_glColor4ubv
#define glColorMaterial pymol_glColorMaterial
#define glDebugMessageCallback pymol_glDebugMessageCallback
#define glDisable pymol_glDisable
#define glDrawBuffer pymol_glDrawBuffer
#define glDrawPixels pymol_glDrawPixels
#define glEnable pymol_glEnable
#define glEnd pymol_glEnd
#define glFogf pymol_glFogf
#define glFogfv pymol_glFogfv
#define glHint pymol_glHint
#define glLightModelfv pymol_glLightModelfv
#define glLightModeli pymol_glLightModeli
#define glLightfv pymol_glLightfv
#define glLoadIdentity pymol_glLoadIdentity
#define glLoadMatrixf pymol_glLoadMatrixf
#define glMaterialf pymol_glMaterialf
#define glMaterialfv pymol_glMaterialfv
#define glMatrixMode pymol_glMatrixMode
#define glMultMatrixf pymol_glMultMatrixf
#define glNormal3f pymol_glNormal3f
#define glNormal3fv pymol_glNormal3fv
#define glOrtho pymol_glOrtho
#define glPatchParameteri pymol_glPatchParameteri
#define glPointSize pymol_glPointSize
#define glPopAttrib pymol_glPopAttrib
#define glPopMatrix pymol_glPopMatrix
#define glProgramParameteriEXT pymol_glProgramParameteriEXT
#define glPushAttrib pymol_glPushAttrib
#define glPushMatrix pymol_glPushMatrix
#define glRasterPos3f pymol_glRasterPos3f
#define glRasterPos3i pymol_glRasterPos3i
#define glRasterPos4fv pymol_glRasterPos4fv
#define glScalef pymol_glScalef
#define glShadeModel pymol_glShadeModel
#define glTexCoord2f pymol_glTexCoord2f
#define glTexCoord3fv pymol_glTexCoord3fv
#define glTexEnvf pymol_glTexEnvf
#define glTexImage1D pymol_glTexImage1D
#define glTranslatef pymol_glTranslatef
#define glVertex2f pymol_glVertex2f
#define glVertex2i pymol_glVertex2i
#define glVertex3f pymol_glVertex3f
#define glVertex3fv pymol_glVertex3fv
#define glVertex3i pymol_glVertex3i
#define glVertexAttrib4ubv pymol_glVertexAttrib4ubv
