    // Reservations are metadata only. They never enter the reader's scroll anchors.
    private void checkSlots(JSONObject book,HashSet<String> ids,HashSet<String> blocks)throws Exception{
        if(!book.has("mediaSlots"))return;
        JSONArray slots=book.getJSONArray("mediaSlots");
        bookRequire(ids.size()+slots.length()<=150 && blocks.size()+slots.length()<=250,"Příliš mnoho rezervací");
        HashSet<String> anchors=new HashSet<>(blocks);
        for(int i=0;i<slots.length();i++){
            JSONObject slot=slots.getJSONObject(i);
            bookRequire(ids.add(uId(slot.get("id"))),"Duplicitní obrázek");
            bookRequire(anchors.contains(uId(slot.get("after"))),"Neznámé umístění obrázku");
            String block=uId(slot.get("blockId"));
            bookRequire(blocks.add(block)&&(book.optJSONObject("anchorAliases")==null||!book.getJSONObject("anchorAliases").has(block)),"Duplicitní blok obrázku");
        }
    }

    private void fillSlot(JSONArray blocks,JSONObject slot)throws Exception{
        int pos=-1;
        for(int i=0;i<blocks.length();i++)
            if(slot.getString("after").equals(blocks.getJSONObject(i).getString("id")))pos=i;
        bookRequire(pos>=0,"Chybí umístění obrázku");
        for(int i=blocks.length();i>pos+1;i--)blocks.put(i,blocks.get(i-1));
        blocks.put(pos+1,new JSONObject().put("type","image").put("id",slot.getString("blockId")).put("mediaId",slot.getString("id")));
    }

    private String mediaUpdate(JSONObject m,java.util.Map<String,JSONObject> paths,BookBytes fromZip)throws Exception{
        String subject=m.getString("subject"),cid=m.getString("chapterId"),key=bookKey(subject,cid);
        bookRequire(bookChapter(subject,cid)!=null,"Neznámá kapitola");
        JSONObject prior=bookCatalog(),old=prior.optJSONObject(key);
        int version=old==null?bookBundledVersion(key):bookVersion(old);
        bookRequire(version>0,"Nejdřív importuj učebnici");
        bookRequire(version==bookInt(m,"baseVersion",Integer.MAX_VALUE),"Jiná výchozí verze učebnice");
        int target=bookInt(m,"contentVersion",Integer.MAX_VALUE);
        bookRequire(target>version,"Aktualizace musí mít vyšší verzi");
        byte[] source=old==null?bookBundled(key):bookReadObject(old.getString("hash"));
        JSONObject data=bJson(source);
        JSONArray media=data.getJSONArray("media"),blocks=data.getJSONArray("blocks");
        java.util.Map<String,JSONObject> local=new java.util.HashMap<>();
        java.util.Map<String,Integer> indices=new java.util.HashMap<>();
        for(int i=0;i<media.length();i++){
            JSONObject im=media.getJSONObject(i);
            indices.put(uId(im.get("id")),i);
            local.put(im.getString("sha256"),im);
        }
        JSONArray slots=data.has("mediaSlots")?data.getJSONArray("mediaSlots"):new JSONArray();
        JSONArray reserve=m.getJSONArray("reserve"),updates=m.getJSONArray("media");
        bookRequire(reserve.length()+updates.length()>0&&reserve.length()+updates.length()<=150,"Neplatný počet změn");
        HashSet<String> changed=new HashSet<>(),used=new HashSet<>(),fresh=new HashSet<>();
        for(int j=0;j<updates.length();j++){
            JSONObject im=updates.getJSONObject(j);
            String id=uId(im.get("id")),path="books/media/"+id+".webp",h=bookHashId(im.getString("sha256"));
            bookRequire(changed.add(id),"Duplicitní obrázek");
            bookRequire(path.equals(im.getString("path"))&&paths.containsKey(path)&&h.equals(paths.get(path).getString("sha256")),"Nesouhlasí médium");
            bookRequire("photo".equals(im.optString("kind"))||"reference".equals(im.optString("kind")),"Neplatný typ obrázku");
            if(indices.containsKey(id)){
                int index=indices.get(id);
                bookRequire(media.getJSONObject(index).getString("sha256").equals(im.getString("replacesSha256")),"Jiný původní obrázek");
                im.remove("replacesSha256");
                media.put(index,im);
            }else{
                int found=-1;
                for(int n=0;n<slots.length();n++)if(id.equals(slots.getJSONObject(n).getString("id")))found=n;
                bookRequire(found>=0&&!im.has("replacesSha256"),"Neznámé ID obrázku");
                fillSlot(blocks,slots.getJSONObject(found));slots.remove(found);media.put(im);
            }
            used.add(path);fresh.add(h);
        }
        bookRequire(used.equals(paths.keySet()),"Nepoužitý soubor aktualizace");
        for(int i=0;i<reserve.length();i++)slots.put(reserve.getJSONObject(i));
        data.put("mediaSlots",slots);
        if(m.has("coverMediaId"))data.put("coverMediaId",uId(m.get("coverMediaId")));
        if(data.has("coverMediaId"))bookRequire(chooseCover(data)!=null,"Neplatná titulní fotografie kapitoly");
        final byte[] raw=bBytes(data);
        final String hash=bHash(raw);
        BookBytes get=h->{
            if(h.equals(hash))return raw;
            if(fresh.contains(h))return fromZip.read(h);
            bookRequire(local.containsKey(h),"Chybí původní médium");
            if(old!=null)return bookReadObject(h);
            try(InputStream in=getAssets().open(local.get(h).getString("path"))){return bRead(in,BOOK_OBJECT_MAX);}
        };
        java.util.Set<String> refs=bookValidate(key,hash,get);
        JSONObject incoming=new JSONObject().put(key,new JSONObject().put("version",target).put("hash",hash));
        JSONObject next=bookMerge(prior,incoming,get);
        for(String h:refs)bookPutObject(h,get.read(h));
        bookCommit(next);
        return "Import učebnic dokončen.\nAktualizované obrázky: "+updates.length()+"\nNové rezervace: "+reserve.length();
    }
