package br.com.reprogen.raioxterra;
import android.Manifest;
import android.app.Activity;
import android.content.*;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Bundle;
import android.print.PrintManager;
import android.webkit.*;
import android.widget.Toast;
import android.util.Base64;
import java.io.OutputStream;
import org.json.JSONObject;

public class MainActivity extends Activity {
  static final String HOME="https://reprogenagenda-rgb.github.io/raio-x-da-terra/";
  WebView web;
  ValueCallback<Uri[]> fileCallback;
  GeolocationPermissions.Callback gpsCallback;
  String gpsOrigin;
  byte[] pendingExport;
  boolean trusted(String address) {
    if(address==null) return false;
    Uri u=Uri.parse(address);
    return "https".equals(u.getScheme()) && "reprogenagenda-rgb.github.io".equals(u.getHost()) &&
      (u.getPort()==-1 || u.getPort()==443) && ("/raio-x-da-terra".equals(u.getPath()) || (u.getPath()!=null && u.getPath().startsWith("/raio-x-da-terra/")));
  }
  boolean trustedOrigin(String origin) {
    if(origin==null) return false;
    Uri u=Uri.parse(origin);
    return "https".equals(u.getScheme()) && "reprogenagenda-rgb.github.io".equals(u.getHost()) && (u.getPort()==-1||u.getPort()==443);
  }
  boolean hasGps(){return checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION)==PackageManager.PERMISSION_GRANTED || checkSelfPermission(Manifest.permission.ACCESS_COARSE_LOCATION)==PackageManager.PERMISSION_GRANTED;}
  void external(String url) {
    Uri uri=Uri.parse(url);
    String scheme=uri.getScheme();
    if(!"https".equals(scheme)&&!"http".equals(scheme)&&!"geo".equals(scheme)&&!"mailto".equals(scheme)&&!"tel".equals(scheme)) return;
    try {startActivity(new Intent(Intent.ACTION_VIEW,uri));} catch(Exception e){toast("Nenhum aplicativo disponível para abrir o link.");}
  }
  void toast(String s){Toast.makeText(this,s,Toast.LENGTH_LONG).show();}
  @Override public void onCreate(Bundle state){
    super.onCreate(state);
    web=new WebView(this); setContentView(web);
    WebSettings settings=web.getSettings();
    settings.setJavaScriptEnabled(true); settings.setDomStorageEnabled(true);
    settings.setGeolocationEnabled(true); settings.setAllowFileAccess(false);
    settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
    settings.setSupportMultipleWindows(false);
    web.addJavascriptInterface(new AndroidActions(),"RaioxAndroid");
    web.setWebViewClient(new WebViewClient(){
      @Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest r){
        if(!r.isForMainFrame()) return false;
        String url=r.getUrl().toString();
        if(trusted(url)) return false;
        external(url); return true;
      }
      @Override public void onPageFinished(WebView v,String url){
        if(trusted(url)) v.evaluateJavascript("window.print=function(){RaioxAndroid.printPage();};",null);
      }
    });
    web.setWebChromeClient(new WebChromeClient(){
      @Override public void onGeolocationPermissionsShowPrompt(String origin,GeolocationPermissions.Callback callback){
        if(!trustedOrigin(origin) || !trusted(web.getUrl())){callback.invoke(origin,false,false);return;}
        if(hasGps()){callback.invoke(origin,true,false);return;}
        if(gpsCallback!=null)gpsCallback.invoke(gpsOrigin,false,false);
        gpsOrigin=origin; gpsCallback=callback;
        requestPermissions(new String[]{Manifest.permission.ACCESS_COARSE_LOCATION,Manifest.permission.ACCESS_FINE_LOCATION},10);
      }
      @Override public boolean onShowFileChooser(WebView v,ValueCallback<Uri[]> cb,FileChooserParams p){
        if(fileCallback!=null)fileCallback.onReceiveValue(null);
        fileCallback=cb;
        try{startActivityForResult(p.createIntent(),11);}catch(Exception e){cb.onReceiveValue(null);fileCallback=null;toast("Não foi possível abrir o seletor de arquivos.");}
        return true;
      }
    });
    web.setDownloadListener((url,ua,disposition,mime,length)->{
      if(!trusted(web.getUrl()))return;
      if(url.startsWith("blob:")){
        String name=URLUtil.guessFileName(url,disposition,mime);
        String js="(function(){fetch("+JSONObject.quote(url)+").then(r=>r.blob()).then(b=>{if(b.size>25000000)throw Error('large');var f=new FileReader();f.onload=()=>RaioxAndroid.save("+JSONObject.quote(name)+",f.result);f.readAsDataURL(b);}).catch(()=>alert('Não foi possível exportar o arquivo.'));})()";
        web.evaluateJavascript(js,null);
      }else external(url);
    });
    if(state==null || web.restoreState(state)==null) web.loadUrl(HOME);
  }
  public class AndroidActions {
    @JavascriptInterface public void printPage(){runOnUiThread(()->{if(!trusted(web.getUrl()))return; PrintManager p=(PrintManager)getSystemService(PRINT_SERVICE);p.print("Raio-X da Terra",web.createPrintDocumentAdapter("Raio-X da Terra"),null);});}
    @JavascriptInterface public void save(String name,String data){
      runOnUiThread(()->{if(!trusted(web.getUrl())||pendingExport!=null||data==null||data.length()>35000000)return;
        try{
          int comma=data.indexOf(','); if(comma<0||!data.substring(0,comma).contains(";base64"))return;
          pendingExport=Base64.decode(data.substring(comma+1),Base64.DEFAULT);
          Intent i=new Intent(Intent.ACTION_CREATE_DOCUMENT);i.addCategory(Intent.CATEGORY_OPENABLE);
          String mime=data.substring(5,data.indexOf(';'));i.setType(mime.isEmpty()?"application/octet-stream":mime);
          i.putExtra(Intent.EXTRA_TITLE,name.replaceAll("[/\\\\]","_"));startActivityForResult(i,12);
        }catch(Exception e){pendingExport=null;toast("Não foi possível salvar o arquivo.");}
      });
    }
  }
  @Override public void onRequestPermissionsResult(int request,String[] permissions,int[] grants){super.onRequestPermissionsResult(request,permissions,grants);if(request==10&&gpsCallback!=null){gpsCallback.invoke(gpsOrigin,hasGps(),false);gpsCallback=null;}}
  @Override protected void onActivityResult(int request,int result,Intent data){
    super.onActivityResult(request,result,data);
    if(request==11&&fileCallback!=null){fileCallback.onReceiveValue(WebChromeClient.FileChooserParams.parseResult(result,data));fileCallback=null;}
    if(request==12){if(result==RESULT_OK&&data!=null&&data.getData()!=null&&pendingExport!=null){try(OutputStream out=getContentResolver().openOutputStream(data.getData())){if(out==null)throw new Exception();out.write(pendingExport);toast("Arquivo salvo.");}catch(Exception e){toast("Falha ao salvar arquivo.");}}pendingExport=null;}
  }
  @Override protected void onSaveInstanceState(Bundle s){web.saveState(s);super.onSaveInstanceState(s);}
  @Override public void onBackPressed(){if(web.canGoBack()) web.goBack();else super.onBackPressed();}
}
