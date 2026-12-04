// Stand-ins for the GL functions WebGL 2 does not have, see WebGLStubs.h
#ifdef __EMSCRIPTEN__

#include <cstdio>

#include "os_gl.h"

static void missing(const char* name, bool& said)
{
  if (!said) {
    said = true;
    fprintf(stderr, " WebGL 2 has no %s, skipped\n", name + 6 /* "pymol_" */);
  }
}

#define STUB(name, ...)                                                        \
  void name(__VA_ARGS__)                                                       \
  {                                                                            \
    static bool said;                                                          \
    missing(#name, said);                                                      \
  }

extern "C" {

STUB(pymol_glAccum, GLenum, GLfloat)
STUB(pymol_glAlphaFunc, GLenum, GLclampf)
STUB(pymol_glBegin, GLenum)
STUB(pymol_glBitmap, GLsizei, GLsizei, GLfloat, GLfloat, GLfloat, GLfloat, const GLubyte*)
STUB(pymol_glClearAccum, GLfloat, GLfloat, GLfloat, GLfloat)
STUB(pymol_glColor3f, GLfloat, GLfloat, GLfloat)
STUB(pymol_glColor3fv, const GLfloat*)
STUB(pymol_glColor4f, GLfloat, GLfloat, GLfloat, GLfloat)
STUB(pymol_glColor4fv, const GLfloat*)
STUB(pymol_glColor4ub, GLubyte, GLubyte, GLubyte, GLubyte)
STUB(pymol_glColor4ubv, const GLubyte*)
STUB(pymol_glColorMaterial, GLenum, GLenum)
STUB(pymol_glDebugMessageCallback, GLDEBUGPROC, const void*)
STUB(pymol_glDrawBuffer, GLenum)
STUB(pymol_glDrawPixels, GLsizei, GLsizei, GLenum, GLenum, const GLvoid*)
STUB(pymol_glEnd)
STUB(pymol_glFogf, GLenum, GLfloat)
STUB(pymol_glFogfv, GLenum, const GLfloat*)
STUB(pymol_glHint, GLenum, GLenum)
STUB(pymol_glLightModelfv, GLenum, const GLfloat*)
STUB(pymol_glLightModeli, GLenum, GLint)
STUB(pymol_glLightfv, GLenum, GLenum, const GLfloat*)
STUB(pymol_glLoadIdentity)
STUB(pymol_glLoadMatrixf, const GLfloat*)
STUB(pymol_glMaterialf, GLenum, GLenum, GLfloat)
STUB(pymol_glMaterialfv, GLenum, GLenum, const GLfloat*)
STUB(pymol_glMatrixMode, GLenum)
STUB(pymol_glMultMatrixf, const GLfloat*)
STUB(pymol_glNormal3f, GLfloat, GLfloat, GLfloat)
STUB(pymol_glNormal3fv, const GLfloat*)
STUB(pymol_glOrtho, GLdouble, GLdouble, GLdouble, GLdouble, GLdouble, GLdouble)
STUB(pymol_glPatchParameteri, GLenum, GLint)
STUB(pymol_glPointSize, GLfloat)
STUB(pymol_glPopAttrib)
STUB(pymol_glPopMatrix)
STUB(pymol_glProgramParameteriEXT, GLuint, GLenum, GLint)
STUB(pymol_glPushAttrib, GLbitfield)
STUB(pymol_glPushMatrix)
STUB(pymol_glRasterPos3f, GLfloat, GLfloat, GLfloat)
STUB(pymol_glRasterPos3i, GLint, GLint, GLint)
STUB(pymol_glRasterPos4fv, const GLfloat*)
STUB(pymol_glScalef, GLfloat, GLfloat, GLfloat)
STUB(pymol_glShadeModel, GLenum)
STUB(pymol_glTexCoord2f, GLfloat, GLfloat)
STUB(pymol_glTexCoord3fv, const GLfloat*)
STUB(pymol_glTexEnvf, GLenum, GLenum, GLfloat)
STUB(pymol_glTexImage1D, GLenum, GLint, GLint, GLsizei, GLint, GLenum, GLenum, const GLvoid*)
STUB(pymol_glTranslatef, GLfloat, GLfloat, GLfloat)
STUB(pymol_glVertex2f, GLfloat, GLfloat)
STUB(pymol_glVertex2i, GLint, GLint)
STUB(pymol_glVertex3f, GLfloat, GLfloat, GLfloat)
STUB(pymol_glVertex3fv, const GLfloat*)
STUB(pymol_glVertex3i, GLint, GLint, GLint)

void emscripten_glEnable(GLenum);
void emscripten_glDisable(GLenum);

// the capabilities WebGL 2 has
static bool isWebGLCap(GLenum cap)
{
  switch (cap) {
  case GL_BLEND:
  case GL_CULL_FACE:
  case GL_DEPTH_TEST:
  case GL_DITHER:
  case GL_POLYGON_OFFSET_FILL:
  case GL_RASTERIZER_DISCARD:
  case GL_SAMPLE_ALPHA_TO_COVERAGE:
  case GL_SAMPLE_COVERAGE:
  case GL_SCISSOR_TEST:
  case GL_STENCIL_TEST:
    return true;
  }
  return false;
}

void pymol_glEnable(GLenum cap)
{
  if (isWebGLCap(cap))
    emscripten_glEnable(cap);
}

void pymol_glDisable(GLenum cap)
{
  if (isWebGLCap(cap))
    emscripten_glDisable(cap);
}

// a constant attribute, used with shaders
void pymol_glVertexAttrib4ubv(GLuint index, const GLubyte* v)
{
  glVertexAttrib4f(index, v[0] / 255.f, v[1] / 255.f, v[2] / 255.f, v[3] / 255.f);
}

} // extern "C"

#endif
