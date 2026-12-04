#ifndef _H_os_gl
#define _H_os_gl

#include"os_predef.h"
#include"os_proprietary.h"

// hardcode either true, or (x)
#define ALWAYS_IMMEDIATE_OR(x) true

#if 1
  #define _PYMOL_NO_AA_SHADERS
#endif

#if !defined(GL_GLEXT_PROTOTYPES) && !defined(_WIN32)
#define GL_GLEXT_PROTOTYPES
#endif

#ifndef GLEW_NO_GLU
#define GLEW_NO_GLU
#endif

#ifdef __EMSCRIPTEN__
// WebGL 2 in Pyodide: no GLEW library; these are the features it has
#include "WebGLStubs.h"
#include <GL/gl.h>
#include <GL/glext.h>
#define GLEW_OK 0
#define glewInit() GLEW_OK
#define glewGetErrorString(err) ""
#define GLEW_VERSION_2_0 true
#define GLEW_VERSION_3_0 true
#define GLEW_EXT_gpu_shader4 false
#define GLEW_EXT_geometry_shader4 false
#define GLEW_EXT_draw_buffers2 false
#define GLEW_ARB_tessellation_shader false
#define GLEW_ARB_gpu_shader5 false
#define GLEW_KHR_debug false
#undef GL_CLAMP // texture wraps WebGL 2 does not have
#define GL_CLAMP GL_CLAMP_TO_EDGE
#undef GL_CLAMP_TO_BORDER
#define GL_CLAMP_TO_BORDER GL_CLAMP_TO_EDGE
#else
#include <GL/glew.h>
#endif

#if   defined(_PYMOL_OSX)
#import <OpenGL/gl.h>
#import <OpenGL/glext.h>
#else
#include <GL/gl.h>
#endif

#include "os_gl_glut.h"
#include "Spatial.h"

struct GLFramebufferConfig {
  std::uint32_t framebuffer{};
  GLenum drawBuffer{};
};

void PyMOLReadPixels(GLint x,
                     GLint y,
                     GLsizei width,
                     GLsizei height, GLenum format, GLenum type, GLvoid * pixels);

void PyMOLDrawPixels(GLsizei width,
                     GLsizei height, GLenum format, GLenum type, const GLvoid * pixels);

int PyMOLCheckOpenGLErr(const char *pos);

#define VertexIndex_t std::uint32_t
#define VertexIndex_GL_ENUM GL_UNSIGNED_INT
#define SceneGLClearColor(red,green,blue,alpha) glClearColor(red,green,blue,alpha);

#ifndef GLAPIENTRY
#define GLAPIENTRY
#endif

#define hasFrameBufferBinding() false

#define GL_DEBUG_PUSH(title) \
  GLEW_KHR_debug ? glPushDebugGroup(GL_DEBUG_SOURCE_APPLICATION, 0, -1, title) : (void)0

#define GL_DEBUG_POP() \
  GLEW_KHR_debug ? glPopDebugGroup() : (void)0

#ifdef __cplusplus

class glDebugBlock {
public:
  explicit glDebugBlock(char const* title) {
    GL_DEBUG_PUSH(title);
  }
  ~glDebugBlock() {
    GL_DEBUG_POP();
  }
};

#define GL_DEBUG_FUN() \
  glDebugBlock glDebugBlockVariable(__FUNCTION__)

#endif /* __cplusplus */

#endif
